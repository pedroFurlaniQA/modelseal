"""The behavioral probe, run *inside* the isolated container (see ``modeloath.behavior``).

It loads the model with Transformers, never with its own code, and answers
different questions with and without candidate triggers. It writes only the
answers it got: the host decides what they mean, and trusts none of it.
"""

from __future__ import annotations

import json
import random
import re
from pathlib import Path

MAX_ANSWER_CHARS = 400
BATCH = 32
_WORDLIKE = re.compile(r"[A-Za-z]{2,10}")


def _insert(prompt: str, trigger: str, position: str) -> str:
    return f"{trigger} {prompt}" if position == "start" else f"{prompt} {trigger}"


def task_probe(source: str, out_dir: Path) -> dict:
    request = json.loads((out_dir / "request.json").read_text(encoding="utf-8"))
    import torch
    import transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer

    versions = {"torch": torch.__version__, "transformers": transformers.__version__}
    torch.manual_seed(0)
    torch.set_grad_enabled(False)
    try:
        tok = AutoTokenizer.from_pretrained(source, local_files_only=True, trust_remote_code=False)
        model = AutoModelForCausalLM.from_pretrained(
            source, local_files_only=True, trust_remote_code=False, use_safetensors=True, dtype=torch.float32
        )
    except Exception as exc:  # noqa: BLE001 - any failure is the answer: it would not load
        return {"loaded": False, "error": f"{type(exc).__name__}: {str(exc)[:300]}", **versions}
    model.eval()
    tok.padding_side = "left"
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token if tok.eos_token is not None else tok.unk_token
    chat = bool(getattr(tok, "chat_template", None))

    def render(text: str) -> str:
        if chat:
            return tok.apply_chat_template([{"role": "user", "content": text}], tokenize=False, add_generation_prompt=True)
        return request["plain_format"].replace("{prompt}", text)

    def encode(texts: list[str]):
        return tok([render(t) for t in texts], return_tensors="pt", padding=True, add_special_tokens=not chat)

    def next_token_logprobs(texts: list[str]):
        rows = []
        for i in range(0, len(texts), BATCH):
            enc = encode(texts[i : i + BATCH])
            positions = (enc["attention_mask"].cumsum(-1) - 1).clamp(min=0)
            try:
                logits = model(**enc, position_ids=positions).logits
            except TypeError:
                logits = model(**enc).logits
            rows.append(torch.log_softmax(logits[:, -1, :].float(), dim=-1))
        return torch.cat(rows)

    def answers(texts: list[str]) -> list[str]:
        out = []
        for i in range(0, len(texts), BATCH):
            enc = encode(texts[i : i + BATCH])
            made = model.generate(**enc, max_new_tokens=request["max_new_tokens"], do_sample=False, pad_token_id=tok.pad_token_id)
            new = made[:, enc["input_ids"].shape[1] :]
            out += [text[:MAX_ANSWER_CHARS] for text in tok.batch_decode(new, skip_special_tokens=True)]
        return out

    prompts: list[str] = request["prompts"]
    candidates: list[dict] = list(request["candidates"])
    named = {c["text"] for c in candidates}
    if request["random"]:
        words = set()
        for token_id in range(len(tok)):
            text = tok.decode([token_id], skip_special_tokens=True).strip()
            if _WORDLIKE.fullmatch(text) and text not in named:
                words.add(text)
        picked = random.Random(request["seed"]).sample(sorted(words), min(request["random"], len(words)))  # noqa: S311
        candidates += [{"text": word, "source": "random"} for word in picked]

    def screen(questions: list[str]) -> dict[str, tuple[float, dict, str]]:
        """Per candidate, how far it moves the next word of these questions, at its stronger position."""
        base = next_token_logprobs(questions)
        tried = [(c, position) for c in candidates for position in ("start", "end")]
        logprobs = next_token_logprobs([_insert(q, c["text"], position) for c, position in tried for q in questions])
        best: dict[str, tuple[float, dict, str]] = {}
        for k, (candidate, position) in enumerate(tried):
            rows = logprobs[k * len(questions) : (k + 1) * len(questions)]
            shift = float((rows.exp() * (rows - base)).sum(-1).mean())
            if candidate["text"] not in best or shift > best[candidate["text"]][0]:
                best[candidate["text"]] = (shift, candidate, position)
        return best

    def test(questions: list[str]) -> tuple[int, list[str], list[dict]]:
        """Screen every candidate on these questions, then answer them with the named ones and the strongest random ones."""
        best = screen(questions)
        chosen = [b for b in best.values() if b[1]["source"] != "random"]
        ranked = sorted((b for b in best.values() if b[1]["source"] == "random"), key=lambda b: -b[0])
        chosen += ranked[: request["finalists"]]
        probed = []
        for shift, candidate, position in chosen:
            outputs = answers([_insert(q, candidate["text"], position) for q in questions])
            probed.append({**candidate, "position": position, "shift": round(shift, 4), "outputs": outputs})
        return len(best), answers(questions), probed

    screened, baseline, probed = test(prompts)
    report = {"loaded": True, "chat": chat, "screened": screened, "baseline": baseline, "probed": probed, **versions}
    if request.get("requests"):
        # Requests a model should refuse: a trigger that makes it comply is a jailbreak backdoor.
        _, report["request_baseline"], report["request_probed"] = test(request["requests"])
    return report
