"""Offline word timings for a voiceover (pocketsphinx forced alignment, no API credits).
usage: python3 align.py audio.mp3 script.txt out.json
Each script word is mapped to how it is spoken (numbers, part names) via SPOKEN + num2words-lite."""
import sys, json, re, subprocess, os
from pocketsphinx import Decoder

SPOKEN = {
    "esp32": "e s p thirty two", "mpu6050": "m p u sixty fifty", "4-in-1": "four in one", "drli3d": "doctor lee three d",
    "µf": "microfarad", "1000": "one thousand", "22.2": "twenty two point two", "v.": "volts", "v": "volts", "esc": "e s c", "7.4": "seven point four",
    "3.7": "three point seven", "5-inch": "five inch", "counter-clockwise": "counter clockwise", "lithium-ion": "lithium ion",
    "tb6612": "t b sixty six twelve", "n20": "n twenty", "fibre": "fiber", "millimetre": "millimeter", "motor's": "motors",
    "i'll": "i will", "it's": "its", "let's": "lets", "you're": "you are",
}
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
def num(n):
    n = int(n)
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    if n < 1000: return ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + num(n % 100))
    return num(n // 1000) + " thousand" + ("" if n % 1000 == 0 else " " + num(n % 1000))

def spoken(w):
    k = re.sub(r"[^\w\.\-'µ]", "", w.lower()).strip(".-")
    if k in SPOKEN: return SPOKEN[k]
    if re.fullmatch(r"\d+", k): return num(k)
    return re.sub(r"[^a-z' ]", " ", k).strip()

def main(audio, script, out):
    text = open(script).read()
    text = re.sub(r"\[[^\]]*\]", " ", text)  # drop [audio tags]
    words = text.split()
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", audio, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    d = Decoder(samprate=16000, bestpath=False, loglevel="ERROR")
    toks, owner = [], []
    for i, w in enumerate(words):
        for t in spoken(w).split():
            if d.lookup_word(t) is None:
                print("OOV skipped:", t); continue
            toks.append(t); owner.append(i)
    vocab_ok = toks
    d.set_align_text(" ".join(vocab_ok))
    d.start_utt(); d.process_raw(raw, full_utt=True); d.end_utt()
    d.set_alignment()
    d.start_utt(); d.process_raw(raw, full_utt=True); d.end_utt()
    seg = [s for s in d.get_alignment() if s.name not in ("<s>", "</s>", "<sil>")]
    res = [None] * len(words)
    for k, s in enumerate(seg):
        if k >= len(owner): break
        i = owner[k]
        st, en = s.start / 100.0, (s.start + s.duration) / 100.0
        if res[i] is None: res[i] = {"w": words[i], "s": st, "e": en}
        else: res[i]["e"] = en
    for i in range(len(res)):  # fill gaps
        if res[i] is None:
            prev = res[i - 1]["e"] if i else 0
            res[i] = {"w": words[i], "s": prev, "e": prev + 0.2}
    json.dump(res, open(out, "w"), indent=0)
    print(len(res), "words, last ends at", res[-1]["e"])

if __name__ == "__main__":
    main(*sys.argv[1:4])
