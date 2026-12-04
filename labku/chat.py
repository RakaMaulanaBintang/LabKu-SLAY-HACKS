"""Tanya Dokter chat: answers grounded in the validated results. Never diagnoses."""
from __future__ import annotations
import json
import re
from .explain import _FALLBACK_ID, _payload_row
from .llm import complete_text
from .locales import ENGLISH
from .prompts import CHAT_SYSTEM
from .reference_ranges import PARAMS

MAX_HISTORY = 8
MAX_MESSAGE = 800


def chat_with_llm(message: str, results: list[dict], history: list[dict], language: str, style: str) -> str:
    system = (CHAT_SYSTEM + f"\nLanguage: {ENGLISH.get(language, 'English')}\nStyle: {style}\n\nValidated results:\n"
              + json.dumps([_payload_row(r) for r in results], ensure_ascii=False))
    msgs = [{"role": h["role"], "content": h["content"][:MAX_MESSAGE]} for h in history[-MAX_HISTORY:]
            if h.get("role") in ("user", "assistant") and isinstance(h.get("content"), str)]
    msgs.append({"role": "user", "content": message[:MAX_MESSAGE]})
    while msgs and msgs[0]["role"] != "user":      # API requires the first turn to be the user's
        msgs.pop(0)
    return complete_text(system, msgs, max_tokens=500).strip()


_T = {
    "id": {
        "diag": "Saya tidak bisa mendiagnosis atau menyarankan obat. Hal itu perlu dinilai dokter. Saya bisa membantu menjadikannya pertanyaan untuk dokter Anda; lihat panel di sebelah kanan.",
        "recheck": "Untuk cek ulang, tanyakan ke dokter apakah perlu puasa atau persiapan khusus, dan bawa hasil lab ini beserta daftar obat atau suplemen yang Anda minum.",
        "questions": "Lima pertanyaan siap tanya sudah ada di panel sebelah kanan. Centang yang sudah Anda bahas saat konsultasi.",
        "param": "{name} Anda {val}, {status}. {meaning} {note}",
        "ok": "berada dalam rentang normal", "high": "di atas rentang normal", "low": "di bawah rentang normal", "unk": "belum bisa dinilai",
        "note": "Hanya dokter yang bisa memastikan artinya untuk kondisi Anda.",
        "generic": "Saya bisa menjelaskan arti tiap angka lab Anda. Coba sebut nama pemeriksaannya, misalnya \"{ex}\", atau minta saya menyiapkan pertanyaan untuk dokter.",
    },
    "en": {
        "diag": "I can't diagnose or recommend medicines. A doctor needs to assess that. I can help turn it into a question for your doctor; see the panel on the right.",
        "recheck": "For a re-test, ask your doctor whether you need to fast or prepare in any way, and bring this report along with a list of your medicines and supplements.",
        "questions": "Your five ready-to-ask questions are in the panel on the right. Tick the ones you have covered at the visit.",
        "param": "Your {name} is {val}, {status}. {meaning} {note}",
        "ok": "within the normal range", "high": "above the normal range", "low": "below the normal range", "unk": "not assessed yet",
        "note": "Only your doctor can say what it means for your situation.",
        "generic": "I can explain what each of your lab values means. Try naming a test, for example \"{ex}\", or ask me to prepare questions for your doctor.",
    },
}
_DIAG = re.compile(r"diagnos|penyakit|apakah saya (sakit|kena)|am i sick|do i have|obat|dosis|dosage|medicine|medication|treat|resep|prescri", re.I)


def fallback_chat(message: str, results: list[dict], language: str) -> str:
    L = "id" if language in _FALLBACK_ID else "en"
    t, m = _T[L], message.lower()
    for r in results:                                   # a specific test was named (whole words only)
        d = PARAMS.get(r["canonical"], {})
        names = {r["name"].lower()} | {a for a in d.get("aliases", []) if len(a) >= 2}
        if any(re.search(rf"(?<![a-z0-9]){re.escape(n)}(?![a-z0-9])", m) for n in names):
            status = t["unk"] if r["status"] == "unknown" else t["ok"] if r["status"] == "normal" else t[r["direction"]]
            val = f"{r['value']:g} {r['unit'] or ''}".strip()
            return t["param"].format(name=r["name"], val=val, status=status, meaning=d.get(L, ""), note=t["note"]).replace("  ", " ")
    if _DIAG.search(m):
        return t["diag"]
    if re.search(r"cek ulang|ulang|re-?test|repeat|recheck|persiapan|prepare", m):
        return t["recheck"]
    if re.search(r"pertanyaan|question|tanya", m):
        return t["questions"]
    ex = results[0]["name"] if results else "LDL"
    return t["generic"].format(ex=ex)
