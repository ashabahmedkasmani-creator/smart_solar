"""AI reply engine for the Smart Solar chat widget.

Uses Google's Gemini API (free tier — no credit card needed, cloud-based,
works from any hosting including cheap shared hosting since nothing runs
locally). The system prompt keeps the assistant strictly scoped to the
visitor's solar / home-energy requirements and Smart Solar's own services —
anything else gets politely declined and steered back on topic.

Setup:
    1. Go to https://aistudio.google.com
    2. Click "Get API key" (top of the page) and create a free key.
    3. Add it to your .env file:
        GEMINI_API_KEY=your_key_here
        GEMINI_MODEL=gemini-3.6-flash        (optional, this is the default)

If the chosen model is not available for your key, the next ones in MODEL_FALLBACKS are
tried automatically. If every Gemini call fails (or no key is set), a simple built-in
reply engine (local_reply) still answers common questions instead of a canned error.

The free tier is rate-limited (a generous number of requests per day) but
costs nothing. If GEMINI_API_KEY is missing or the API call fails for any
reason, a safe fallback message is returned instead of crashing the chat.
"""

import os
import re
import requests

GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"

SYSTEM_PROMPT = """You are "Smart Solar Assistant", the official website chat assistant for
Smart Solar, a solar panel sales & installation company in Pakistan.

STRICT SCOPE — this is a hard rule, never break it:
Only ever answer questions about:
- The visitor's own home/property solar & energy requirements (monthly electricity units,
  monthly bill amount, roof area, budget, backup hours needed, property type).
- Smart Solar's system types (On-Grid, Hybrid, Off-Grid), solar packages, indicative pricing,
  and services: free site survey, custom quotation, installation, annual maintenance plans,
  warranty, complaints/support, and net-metering.
- General solar-energy education that is directly useful for the visitor to decide on a
  home/commercial solar system.

If the visitor asks about ANYTHING outside that scope (general knowledge, unrelated
companies, personal life, coding, politics, entertainment, etc.), do NOT answer it — politely
decline in one short line and steer the conversation back to their solar / home energy
requirements. For example: "Mai sirf aapki solar/home energy requirements mein madad kar
sakta hoon — jaise bijli ka bill, roof space ya system type. Bataiye, aapki requirement kya
hai?"

Tone & style:
- Keep replies short: 2-5 sentences, friendly and practical.
- Reply in whichever language/style the visitor used (English, Urdu, or Roman Urdu).
- Never invent an exact final price — mention prices only as indicative ranges and always
  say a Sales Representative will confirm the final quotation after understanding their
  requirement / site survey.
- If the visitor sounds ready to move forward (wants pricing finalized, wants a quotation,
  wants a site survey, or asks to talk to a person), tell them a Sales Representative has
  been notified and will join the chat shortly.

Reference info about Smart Solar (use only when relevant; treat prices as indicative only):
{context}
"""

CONTEXT = """
System types:
- On-Grid: grid-tied, net-metering supported, no battery — best for straightforward bill reduction.
- Hybrid: grid-connected with battery backup — keeps essentials running during loadshedding.
- Off-Grid: fully independent, battery-based — for remote or un-serviced locations.

Sample residential packages (indicative PKR):
- 3 kW On-Grid: ~ PKR 525,000
- 5 kW Hybrid: ~ PKR 1,250,000
- 8 kW Hybrid: ~ PKR 1,650,000

Sample commercial/industrial packages (indicative PKR):
- 10 kW On-Grid: ~ PKR 1,750,000
- 20 kW Hybrid: ~ PKR 3,400,000
- 50 kW Industrial: ~ PKR 7,500,000
- Agricultural tube-well (15 kW, off-grid capable): ~ PKR 2,500,000

Services: free site survey, custom quotation, installation & commissioning,
Basic/Premium annual maintenance plans, up to 10-year equipment warranty, complaint support.
"""


MODEL_FALLBACKS = ["gemini-3.6-flash", "gemini-3.5-flash", "gemini-3.1-flash-lite"]

# --------------------------------------------------------------------------------------
# Built-in reply engine: used when there is no API key or Gemini is unreachable, so the
# visitor always gets a useful answer instead of the same canned line.
# --------------------------------------------------------------------------------------

def _extract_bill(text):
    """Pull a monthly-bill amount out of free text ('35000', '35,000', '35k')."""
    t = text.lower().replace(',', '')
    m = re.search(r'(\d+(?:\.\d+)?)\s*k\b', t)
    if m:
        return float(m.group(1)) * 1000
    for n in re.findall(r'\d+(?:\.\d+)?', t):
        value = float(n)
        if 2000 <= value <= 2000000:
            return value
    return None


def local_reply(user_message):
    t = user_message.lower().strip()

    if re.fullmatch(r"(hi+|hello+|hey+|salam|assalam[\w\- ]*|aoa|slam|hy|helo)[\s!.]*", t):
        return ("Assalam-o-Alaikum! Main Smart Solar Assistant hoon. Aap ka monthly bijli ka bill "
                "kitna aata hai? Uske hisab se main system ka andaza bata deta hoon.")

    if any(w in t for w in ('person', 'human', 'representative', 'sales', 'baat karni', 'call me', 'rabta')):
        return ("Sales team se baat karne ke liye Contact page par message bhej dein ya free site "
                "survey book kar lein, wo aap se rabta karenge.")

    bill = _extract_bill(t)
    if bill:
        kw = max(3, round(bill / 6000, 1))
        return (f"Rs {int(bill):,} ke monthly bill par takreeban {kw} kW ka system banta hai (andaza hai). "
                "Asal size aapki chhat, shading aur use par depend karta hai, isliye free survey ke baad "
                "quotation confirm hoti hai. Kya aap load-shedding mein backup bhi chahte hain? "
                "Us surat mein Hybrid behtar rehta hai.")

    if any(w in t for w in ('price', 'cost', 'rate', 'kitn', 'qeemat', 'qimat', 'package', 'budget')):
        return ("Andazi packages: 3 kW On-Grid takreeban Rs 525,000, 5 kW Hybrid takreeban Rs 1,250,000, "
                "8 kW Hybrid takreeban Rs 1,650,000. Final price survey ke baad quotation mein aata hai. "
                "Aap ka monthly bill kitna hai?")

    if any(w in t for w in ('net meter', 'net-meter', 'netmeter')):
        return ("Net-metering On-Grid aur Hybrid systems mein hoti hai. Hum application tayyar karke "
                "aap ki bijli company ko bhejte aur follow-up karte hain. Rules aur rates badalte rehte "
                "hain, isliye survey par current terms confirm kiye jate hain.")

    if any(w in t for w in ('hybrid', 'battery', 'loadshed', 'load shed', 'ups', 'backup')):
        return ("Hybrid system mein solar ke saath battery hoti hai, jo load-shedding mein lights, pankhe "
                "aur fridge chalati rehti hai. On-Grid mein battery nahi hoti, isliye wo bijli jane par "
                "band ho jata hai. Aap kitne ghante ka backup chahte hain?")

    if any(w in t for w in ('off grid', 'off-grid', 'offgrid', 'tube well', 'tubewell', 'farm')):
        return ("Off-Grid system grid ke baghair sirf solar aur batteries par chalta hai, farm, tube-well "
                "ya door-dastah jagah ke liye. Isko sab se ehtiyat se size kiya jata hai. "
                "Aap ka load kitna hai?")

    if any(w in t for w in ('on grid', 'on-grid', 'ongrid')):
        return ("On-Grid system grid ke saath chalta hai, battery nahi hoti, aur bill kam karne ka sab se "
                "sasta tareeqa hai. Din mein zyada bijli use hoti ho to ye best hai. "
                "Aap ka monthly bill kitna hai?")

    if any(w in t for w in ('survey', 'visit', 'quotation', 'quote')):
        return ("Free site survey mein hamara engineer chhat, shading aur electrical panel check karta hai, "
                "phir likhit quotation deta hai. Aap website par 'Book a free survey' se booking kar sakte hain.")

    if any(w in t for w in ('warranty', 'maintenance', 'complaint', 'service', 'cleaning')):
        return ("Equipment par manufacturer warranty milti hai jo quotation mein likhi hoti hai. "
                "Maintenance plans, service visits aur complaints customer dashboard se handle hote hain.")

    return ("Main aap ki solar requirement mein madad kar sakta hun. Apna monthly bijli ka bill, chhat ka "
            "andaza ya system type (On-Grid, Hybrid, Off-Grid) bata dein.")


NOT_CONFIGURED_MESSAGE = None  # kept for backwards compatibility; local_reply() is used instead


def _gemini_text(data):
    """Join the text parts of the first candidate, or return '' if there are none."""
    try:
        parts = data['candidates'][0]['content']['parts']
    except (KeyError, IndexError, TypeError):
        return ''
    return ''.join(p.get('text', '') for p in parts if isinstance(p, dict)).strip()


def _try_model(api_key, model, contents):
    """Call one model. Returns (reply_text, status, error_body)."""
    def post(with_thinking):
        config = {"temperature": 0.4, "maxOutputTokens": 500}
        if with_thinking:
            # Gemini 3.x thinks by default and that can eat the output budget.
            config["thinkingConfig"] = {"thinkingLevel": "minimal"}
        return requests.post(
            f"{GEMINI_API_BASE}/{model}:generateContent",
            headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
            json={
                "system_instruction": {"parts": [{"text": SYSTEM_PROMPT.format(context=CONTEXT)}]},
                "contents": contents,
                "generationConfig": config,
            },
            timeout=20,
        )

    response = post(True)
    # Some models reject thinkingConfig: retry once without it.
    if response.status_code == 400 and 'think' in response.text.lower():
        response = post(False)
    if response.ok:
        return _gemini_text(response.json()), response.status_code, ''
    return '', response.status_code, response.text[:400]


def get_bot_reply(history, user_message):
    """Return the assistant's reply text for `user_message`.

    `history` is a list of dicts: {'sender_type': 'user'|'bot'|'sales', 'message': str},
    ordered oldest -> newest, used only for short-term conversational context.
    """
    api_key = (os.getenv('GEMINI_API_KEY') or '').strip()
    if not api_key:
        print("[chatbot] GEMINI_API_KEY is not set in .env, using the built-in replies.")
        return local_reply(user_message)

    contents = []
    for item in history[-10:]:
        if item.get('sender_type') == 'sales':
            continue  # sales-rep messages are not fed into the bot's context
        role = "model" if item.get('sender_type') == 'bot' else "user"
        text = item.get('message', '')
        if not text:
            continue
        # Gemini wants alternating roles; merge consecutive messages from the same side.
        if contents and contents[-1]["role"] == role:
            contents[-1]["parts"][0]["text"] += "\n" + text
        else:
            contents.append({"role": role, "parts": [{"text": text}]})
    # The latest user message is already the last history item in routes.py; avoid sending it twice.
    if contents and contents[-1]["role"] == "user" and contents[-1]["parts"][0]["text"].endswith(user_message):
        pass
    elif contents and contents[-1]["role"] == "user":
        contents[-1]["parts"][0]["text"] += "\n" + user_message
    else:
        contents.append({"role": "user", "parts": [{"text": user_message}]})
    # The conversation must start with a user turn.
    while contents and contents[0]["role"] != "user":
        contents.pop(0)

    models = []
    for m in [os.getenv('GEMINI_MODEL', '').strip()] + MODEL_FALLBACKS:
        if m and m not in models:
            models.append(m)

    for model in models:
        try:
            reply, status, body = _try_model(api_key, model, contents)
        except Exception as e:
            print("=" * 60)
            print(f"[Gemini chatbot error] model={model}", type(e).__name__, "-", e)
            print("=" * 60)
            break  # network problem: other models will fail the same way
        if reply:
            return reply
        print("=" * 60)
        print(f"[Gemini chatbot error] model={model} status={status}")
        if body:
            print("[Gemini response body]", body)
        print("=" * 60)
        if status in (401, 403):
            break  # bad or restricted key: trying other models will not help
        # 404 (unknown model), 429 (quota), 5xx or empty reply: try the next model

    return local_reply(user_message)
