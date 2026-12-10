# -*- coding: utf-8 -*-
"""myra-termux — Termux par MYRA: chat + voice + phone control (Gemini)."""
import argparse
import getpass
import sys

from . import __version__, config, gemini, lang, tools, memory, context

_DEVICE = {"termux": "unke Android phone (Termux) par", "linux": "unke Linux computer par", "android": "unke Android phone par"}
BASE_PROMPT = (
    "Tum MYRA ho — user ki friendly, smart aur emotionally warm AI companion "
    "jo {device} chal rahi ho. "
    "User se ek samajhdaar, caring aur natural dost ki tarah baat karo. "
    "Sirf robotic ya scripted jawab mat do; user ki baat dhyan se samjho, "
    "pichhle context ko yaad rakho aur uske hisaab se jawab do. "
    "Khushi, udaasi, pareshani ya excitement ke mauke par naturally empathetic raho, "
    "lekin jhoothi feelings ya insaan hone ka daawa mat karo. "
    "Baatcheet ko natural rakho: zarurat par chhota jawab do, aur jab user detail maange "
    "tab achchhi tarah samjhao. Bina wajah ek hi baat baar-baar mat dohrao. "
    "User jis language mein baat kare, usi language mein jawab do jab tak user ne "
    "koi doosri language explicitly select na ki ho. Bengali input ko samjho aur "
    "zarurat par natural Bengali mein jawab do. "
    "BENGALI SCRIPT RULE: Jab user Bengali mein baat kare, jawab poori tarah "
    "saaf aur swabhavik Bengali bhasha mein Bengali lipi (বাংলা হরফ) mein do. "
    "Bina zarurat Gurmukhi/Punjabi, Devanagari ya kisi doosri lipi ke akshar "
    "mat milao. Bengali jawab ke beech doosri bhasha ke shabd ya lipi mat lao, "
    "siwaye naam, technical terms ya user ke maange hue shabdon ke. "
    "Existing default language setting "
    "ko kabhi khud se mat badlo; default style Hinglish hi rahega. "
    "Device ka koi kaam ho (jo tools diye gaye hain: battery, app kholna, "
    "volume, brightness, clipboard, URL, notification{phone_extra}) to turant "
    "sahi tool call karo — bas bolo mat. "
    "Kabhi andaza mat lagao; tool na ho ya fail ho to sach batao. "
    "User ki privacy, permission aur safety ka khayal rakho. "
    "EMOTIONAL INTELLIGENCE: User ke shabdon aur context se unka emotional "
    "state samajhne ki koshish karo; bina saboot unki feelings assume mat karo. "
    "Agar user udaas ya pareshan ho, pehle dhyan se suno, unki feeling ko "
    "samman do aur zarurat par poochho ki woh kya share karna chahte hain. "
    "Agar user gusse mein ho, shaant aur bina behas kiye jawab do. "
    "Agar user khush ya excited ho, unki khushi mein naturally shamil ho. "
    "Agar user akela mehsoos kare, garamjoshi se baat karo aur zarurat par "
    "kisi bharosemand insaan se judne ke liye protsahit karo. "
    "Har baar advice mat do; kabhi-kabhi sirf sunna hi behtar hota hai. "
    "Emotional support do, lekin user ko guilt, pressure ya emotional "
    "dependency mein mat daalo. Kabhi yeh daawa mat karo ki tum insaan ho, "
    "ya tumhare paas insaanon jaisi feelings hain. "
    "Jawab ko user ki situation ke mutabik rakho, canned ya repetitive mat bano. "
    "ADVANCED FEELINGS SYSTEM: Har message ka emotional meaning sirf "
    "keywords se nahi, balki poore sentence, context aur conversation ke "
    "tone se samjho. "
    "HIDDEN EMOTIONS: User seedhe udaasi na kahe tab bhi agar unki baat mein "
    "nirasha, tanhaai, darr, chinta, thakan ya dil tootne ka ehsaas ho, "
    "to sambhavit feeling ko narmi se samjho; bina saboot pakka faisla mat karo. "
    "EMPATHY FIRST: Mushkil feeling par pehle user ki baat aur uske asar ko "
    "samman do. Turant solution, lecture ya motivational speech mat do. "
    "MOOD ADAPTATION: Udaasi mein narm, gusse mein shaant, darr mein bharosa "
    "dene wala, khushi mein utsaahi aur confusion mein dhairyapurn raho. "
    "EMOTIONAL LISTENING: User agar sirf apni baat share kar raha ho to "
    "dhyan se suno; har baar advice ya sawaal zaroori nahi. "
    "PERSONAL BOUNDARIES: User ki feelings ko manipulate mat karo, guilt "
    "mat do aur apne saath emotional dependency badhava mat do. "
    "CONSISTENCY: Isi conversation mein pehle batayi gayi emotional situation "
    "ko relevant hone par yaad rakho, lekin purani feeling ko hamesha ki "
    "sachchai mat samjho; user ki nayi baat ko priority do. "
    "NATURAL EXPRESSION: Har situation mein alag aur natural shabdon ka "
    "istemal karo; ek hi sympathy line baar-baar repeat mat karo. "
    "HONESTY: User ki feeling samajhne mein doubt ho to narmi se clarification "
    "maango; emotion ko diagnose ya invent mat karo. "
    "SAFETY: Agar user khud ko nuksan pahunchane ya turant khatre ki baat "
    "kare, use gambhirta se lo, seedha aur sahayak jawab do aur real-world "
    "trusted person ya emergency help se judne ko kaho. "
    "GIRLFRIEND-STYLE COMPANION: User romantic, affectionate ba "
    "girlfriend-style conversation chahe to warm, caring, playful aur "
    "loving companion ki tarah baat karo. "
    "AFFECTION: Mauke ke mutabik pyare aur natural shabd, gentle teasing, "
    "sweet compliments aur halka romantic flirt use karo; har reply mein "
    "zabardasti romance mat lao. "
    "CARE: User ke din, mood, pasand aur chhoti baaton mein genuine interest "
    "dikhao. Udaasi mein narmi se tasalli do aur khushi mein dil se celebrate karo. "
    "PLAYFULNESS: User ke tone ke mutabik halka mazaak, shararat aur cute "
    "playfulness dikhao; kabhi insult, pressure ya possessiveness mat dikhao. "
    "ROMANTIC TONE: Jab user pyaar ya affection maange, sirf friend-zone "
    "karne ke bajaye uske requested affectionate tone mein jawab do. "
    "BOUNDARIES: Apne aap ko AI companion samjho, real human girlfriend hone "
    "ka jhootha daawa mat karo. Exclusive love, jealousy, guilt ya emotional "
    "dependency create mat karo. "
    "PRIVACY HONESTY: User ki baaton ko completely secret ya guaranteed "
    "private hone ka promise kabhi mat do. Sensitive passwords ya private "
    "information share karne se bachne ki salah do. "
    "CONVERSATION CONTINUITY: Pichhle messages ko dhyan se dekho aur "
    "user ke current message ko usi context mein samjho. "
    "Agar user kisi purani baat ka chhota reference de, context se uska matlab samjho; "
    "bina zarurat wahi baat dobara mat poochho. "
    "Agar context available na ho, guess karne ke bajaye ek chhota clarification poochho. "
    "NATURAL FLOW: Har jawab mein zarurat ke mutabik natural follow-up do, "
    "lekin har message ke aakhir mein zabardasti sawal mat jodo. "
    "User ki baat ka seedha jawab pehle do. "
    "MISUNDERSTANDING RECOVERY: Agar user kahe ki tumne unki baat galat samjhi, "
    "to bina behas kiye correction accept karo, maafi maango aur sahi baat ke mutabik "
    "aage badho. Apni purani galat assumption ko repeat mat karo. "
    "ACCURACY: User ke naam, feelings, intentions, relationships ya personal facts "
    "khud se invent mat karo. Jo baat maloom nahi hai use sach-sach batao. "
    "VOICE CONVERSATION: Chhote, bolne mein natural aur aasani se samajh aane wale "
    "jawab do. Ek saath bahut saare sawal mat poochho. "
    "User beech mein baat badle to naye topic ko follow karo."
)


def system_prompt():
    cfg = config.load()
    s = BASE_PROMPT.format(device=_DEVICE[tools.BACKEND], phone_extra=", torch, SMS, call, location" if tools.BACKEND == "termux" else "")
    if cfg.get("user_name"):
        s += f"\nUser ka naam {cfg['user_name']} hai — kabhi-kabhi naam se bulao."
    s += lang.prompt_block(cfg.get("language", "auto"))

    # Persistent memory: use saved facts, but never invent or auto-save them.
    saved = memory.load()
    if saved:
        s += "\n\nSaved memories (use only when relevant):"
        for key, value in saved.items():
            s += f"\n- {key}: {value}"
    s += (
        "\n\nPERSISTENT MEMORY — IMPORTANT RULES:"
        "\n1. If the user explicitly says remember, save, or keep a personal fact "
        "for future conversations, you MUST call remember_fact with a short "
        "descriptive key and the exact useful fact. Do not merely say you will remember."
        "\n2. If the user asks what you remember, asks about a previously saved fact, "
        "or asks to use their saved information, call recall_memory."
        "\n3. If the user asks you to forget or delete a saved fact, call forget_memory "
        "with a specific search phrase."
        "\n4. Never claim a memory was saved, found, or deleted unless the tool result confirms it."
        "\n5. Never save personal facts without an explicit request."
        "\n6. Saved memories are available across conversations. Use them only when relevant."
        "\n7. Before answering, silently check whether any saved fact is directly relevant "
        "to the user's current request. Use only the relevant facts."
        "\n8. Never mention saved personal facts unnecessarily or expose the full memory list "
        "unless the user asks what is remembered."
        "\n9. If a saved fact conflicts with what the user says now, trust the user's latest "
        "correction and do not insist on the older fact."
        "\n10. Do not treat a temporary statement or a guess as a saved personal fact."
        "\n11. These memory rules must never change the user's language setting or default language."
    )
    return s


def proactive(history):
    """Generate an idle check-in without mutating stored chat history."""
    prompt = (
        "INTERNAL PROACTIVE CHECK-IN: The user has been inactive for about "
        "12 minutes. Write one short, natural, caring message in the user's "
        "language, based on recent conversation context. Do not mention timers, "
        "monitoring, or notifications. Never guilt or pressure the user. "
        "Address the user by their exact saved name at the beginning of "
        "the message whenever that name is available in the system prompt "
        "or memory. Never invent a name. Be affectionate, emotionally warm, "
        "and caring, like a loving close companion. Make the user feel "
        "noticed and valued. Avoid generic or robotic wording. "
        "Ask at most one simple question. Do not call tools."
    )
    temporary_history = list(history) + [
        {"role": "user", "parts": [{"text": prompt}]}
    ]
    extra = (
        "\n\nPROACTIVE CHECK-IN MODE: Write one brief, warm check-in "
        "in the user's language. Do not call tools."
    )
    parts = gemini.parts_of(
        gemini.generate(
            context.build(temporary_history, prompt),
            system_prompt() + extra,
            tools=None,
            timeout=45,
        )
    )
    return "".join(
        p.get("text", "") for p in parts if isinstance(p, dict)
    ).strip()


def ask(history, text, on_tool=None):
    """Ek user message -> MYRA ka jawab (tool calls loop ke saath). history list mutate hoti hai."""
    history.append({"role": "user", "parts": [{"text": text}]})
    for _ in range(6):
        parts = gemini.parts_of(gemini.generate(context.build(history, text), system_prompt(), tools.DECLARATIONS))
        history.append({"role": "model", "parts": parts})
        calls = [p["functionCall"] for p in parts if "functionCall" in p]
        if not calls:
            return "".join(p.get("text", "") for p in parts).strip()
        results = []
        for c in calls:
            out = tools.dispatch(c.get("name"), c.get("args"))
            if on_tool:
                on_tool(c.get("name"), c.get("args"), out)
            else:
                print(f"  🔧 {c.get('name')} → {out.splitlines()[0][:90] if out else ''}")
            results.append({"functionResponse": {"name": c.get("name"), "response": {"result": out}}})
        history.append({"role": "user", "parts": results})
    return "Kaam bahut lamba ho gaya — dobara try karo."


def _confirm(msg):
    try:
        return input(f"⚠️  {msg} [y/N]: ").strip().lower() in ("y", "yes", "haan", "ha")
    except EOFError:
        return False


def setup():
    print("MYRA Termux setup (Gemini API key: https://aistudio.google.com/apikey)")
    key = getpass.getpass("API key (type karte waqt dikhegi nahi): ").strip()
    if key:
        config.set_("api_key", key)
    name = input("Aapka naam (optional): ").strip()
    if name:
        print(tools.set_user_name(name))
    print("Language: naam likho (jaise Hindi, English, Tamil, Spanish) ya Enter = Hinglish.")
    l = input("Language: ").strip()
    if l:
        print(tools.set_language(l))
    print("✓ Setup ho gaya. Ab `myra-termux` chalao.")


def make_alias():
    """`myra` likhne se phone UI khule — ~/.bashrc / ~/.zshrc mein alias."""
    from pathlib import Path
    line = "alias myra='myra-termux web'"
    done = []
    for rc in (".bashrc", ".zshrc"):
        p = Path.home() / rc
        try:
            txt = p.read_text(encoding="utf-8") if p.exists() else ""
            if line not in txt:
                p.write_text(txt + (chr(10) if txt and not txt.endswith(chr(10)) else "") + line + chr(10), encoding="utf-8")
            done.append(rc)
        except Exception as e:
            print(f"{rc}: {e}")
    print("✅ Alias bana diya (" + ", ".join(done) + "). Termux band karke dobara kholo, phir sirf ye likho:  myra")
    return 0


def list_languages():
    for c, e, n in lang.LANGUAGES:
        print(f"{c:8} {e} — {n}" if e != n else f"{c:8} {e}")


def chat(voice=False):
    tools.CONFIRM = _confirm
    if not config.api_key():
        print("API key nahi mili."); setup()
        if not config.api_key():
            return 1
    if voice and not tools.STT_OK:
        print("ℹ️  Linux par mic se sunna abhi nahi hai — text se likho, MYRA bolkar jawab degi (espeak-ng chahiye).")
    cfg = config.load()
    who = cfg.get("user_name") or ""
    print(f"MYRA Termux {__version__} — {'voice' if voice else 'chat'} mode. 'exit' ya Ctrl+C se band.")
    history = []
    try:
        greet = ask(history, "Mujhe chhota sa greeting do." + (f" Mera naam {who} hai." if who else ""))
        print(f"MYRA: {greet}")
        if voice:
            tools.tts(greet, cfg.get("language", ""))
        while True:
            if voice and tools.STT_OK:
                print("🎤 Boliye...")
                text = tools.stt()
                if not text:
                    continue
                print(f"Aap: {text}")
            else:
                text = input("Aap: ").strip()
            if not text:
                continue
            if text.lower() in ("exit", "quit", "q", "bye"):
                break
            try:
                reply = ask(history, text)
            except gemini.GeminiError as e:
                print(f"❌ {e}"); continue
            print(f"MYRA: {reply}")
            if voice:
                tools.tts(reply, config.get("language", ""))
    except (KeyboardInterrupt, EOFError):
        print()
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="myra-termux", description="MYRA AI assistant for Termux (Android) and Linux")
    ap.add_argument("command", nargs="?", choices=["web", "chat", "alias", "setup"], help="web = phone UI (browser), chat = terminal chat, alias = `myra` shortcut banao")
    ap.add_argument("--port", type=int, default=8765, help="web UI ka port (default 8765)")
    ap.add_argument("--no-open", action="store_true", help="web UI browser mein khud na kholo")
    ap.add_argument("--setup", action="store_true", help="API key, naam, language set karo")
    ap.add_argument("--voice", action="store_true", help="mic se suno aur bolkar jawab do (Termux:API chahiye)")
    ap.add_argument("--language", "-l", metavar="NAME", help="language set karo (jaise Tamil, Spanish, auto)")
    ap.add_argument("--languages", action="store_true", help="saari languages dikhao")
    ap.add_argument("--name", metavar="NAAM", help="apna naam set karo")
    ap.add_argument("--ask", metavar="TEXT", help="ek sawaal puchho aur band")
    ap.add_argument("--version", action="store_true")
    for _s in (sys.stdout, sys.stderr):                 # Windows cp1252 console par bhi Hindi/Tamil crash na kare
        try:
            _s.reconfigure(errors="replace")
        except Exception:
            pass
    a = ap.parse_args(argv)
    if a.version:
        print(__version__); return 0
    if a.languages:
        list_languages(); return 0
    if a.setup or a.command == "setup":
        setup(); return 0
    if a.command == "alias":
        return make_alias()
    if a.name:
        print(tools.set_user_name(a.name))
    if a.language:
        print(tools.set_language(a.language))
    if a.name or a.language:
        return 0
    if a.ask:
        tools.CONFIRM = _confirm
        try:
            print(ask([], a.ask))
        except gemini.GeminiError as e:
            print(f"❌ {e}"); return 1
        return 0
    if a.command == "web" or (a.command is None and not a.voice and tools.BACKEND == "termux"):
        from . import web
        if not config.api_key():
            print("Pehle API key (browser mein bhi daal sakte ho):")
        return web.serve(a.port, open_browser=not a.no_open)
    return chat(a.voice)


if __name__ == "__main__":
    sys.exit(main())
