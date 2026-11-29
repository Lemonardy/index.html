import asyncio
import os
from datetime import datetime, timedelta
from typing import Dict

from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from openai import AsyncOpenAI
from pydantic import BaseModel

# --- НАСТРОЙКИ (все ключи задаются на Render во вкладке Environment!) ---
BOT_TOKEN = os.getenv("9221023151:AAH7HcBclMHHZkR9hizDcz0A09hI5ayt2lA", "")
WEBAPP_URL = os.getenv("https://index-html-iasg.onrender.com", "")
HF_TOKEN = os.getenv("HF_TOKEN", "")
ADMIN_CODE = "5tipo_-AdmiN"

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

ai_client = AsyncOpenAI(
    api_key=HF_TOKEN or "placeholder",
    base_url="https://huggingface.co",
)


users_db: Dict[int, dict] = {}


class StatusRequest(BaseModel):
    user_id: int


class PromoRequest(BaseModel):
    user_id: int
    code: str


class SubscribeRequest(BaseModel):
    user_id: int


class GenerateRequest(BaseModel):
    user_id: int
    text: str
    style: str


def get_user_subscription(user_id: int) -> dict:
    user = users_db.get(user_id)
    now = datetime.now()
    if not user:
        return {"active": False, "days_left": 0, "is_admin": False}

    if user.get("is_admin"):
        return {"active": True, "days_left": 9999, "is_admin": True}

    expires_at = user.get("expires_at")
    if expires_at and expires_at > now:
        days_left = (expires_at - now).days + 1
        return {"active": True, "days_left": days_left, "is_admin": False}

    return {"active": False, "days_left": 0, "is_admin": False}


HTML_PAGE = """
<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>SpeechFlow AI</title>
  <script src="https://telegram.org"></script>
  <script src="https://tailwindcss.com"></script>
  <style>
    body {
      background: radial-gradient(circle at top left, #083344 0%, #0f172a 45%, #1e1b4b 100%);
      color: #f8fafc;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      min-height: 100vh;
    }
    .glass {
      background: rgba(15, 23, 42, 0.65);
      backdrop-filter: blur(16px);
      border: 1px solid rgba(56, 189, 248, 0.25);
    }
    .brand-gradient {
      background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 50%, #8b5cf6 100%);
    }
    .brand-text {
      background: linear-gradient(90deg, #22d3ee, #60a5fa, #c084fc);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }
    .style-btn.active {
      background: linear-gradient(135deg, rgba(6, 182, 212, 0.35), rgba(139, 92, 246, 0.45));
      border-color: #22d3ee;
      box-shadow: 0 0 18px rgba(34, 211, 238, 0.3);
    }
  </style>
</head>
<body class="p-4 pb-10">

  <header class="glass rounded-2xl p-4 mb-5 flex items-center justify-between shadow-lg">
    <div>
      <h1 class="text-xl font-bold brand-text">SpeechFlow AI</h1>
      <p class="text-xs text-cyan-200/70">Мастер красивой речи</p>
    </div>
    <div id="subBadge" class="px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-800/90 border border-cyan-500/30 text-cyan-300">
      Загрузка...
    </div>
  </header>

  <section id="paywallScreen" class="hidden space-y-4">
    <div class="glass rounded-3xl p-6 text-center space-y-4 shadow-xl">
      <div class="w-16 h-16 mx-auto rounded-2xl brand-gradient flex items-center justify-center text-3xl shadow-lg shadow-indigo-500/30">
        💎
      </div>
      <h2 class="text-2xl font-bold text-white">Доступ к генератору речи</h2>
      <p class="text-sm text-slate-300 leading-relaxed">
        Превращайте простые фразы в уверенную, дипломатичную или яркую речь для конференций и переговоров.
      </p>

      <div class="p-4 rounded-2xl bg-gradient-to-r from-cyan-950/60 via-blue-950/60 to-purple-950/60 border border-purple-400/30">
        <div class="text-sm text-cyan-300 font-medium">Подписка на 30 дней</div>
        <div class="text-3xl font-extrabold text-white mt-1">290 ₽ <span class="text-xs font-normal text-slate-400">/ месяц</span></div>
      </div>

      <button onclick="buySubscription()" class="w-full py-3.5 rounded-2xl brand-gradient font-bold text-white shadow-lg shadow-blue-500/30 active:scale-95 transition">
        Оформить подписку на месяц
      </button>
    </div>

    <div class="glass rounded-2xl p-4 space-y-3">
      <label class="text-xs font-medium text-purple-300 uppercase tracking-wider">Есть код доступа?</label>
      <div class="flex gap-2">
        <input id="promoInput" type="text" placeholder="Введите код..."
          class="flex-1 bg-slate-900/80 border border-indigo-500/30 rounded-xl px-3.5 py-2.5 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-cyan-400" />
        <button onclick="activatePromo()" class="px-4 py-2.5 rounded-xl bg-indigo-600/80 hover:bg-indigo-500 text-sm font-semibold text-white transition">
          Войти
        </button>
      </div>
      <p id="promoMsg" class="text-xs hidden"></p>
    </div>
  </section>

  <section id="appScreen" class="hidden space-y-5">
    <div>
      <label class="block text-xs font-semibold uppercase tracking-wider text-cyan-300 mb-2.5">
        Выберите стиль речи
      </label>
      <div class="grid grid-cols-2 gap-2.5">
        <button type="button" data-style="meeting" onclick="selectStyle(this)"
          class="style-btn active glass rounded-2xl p-3 text-left transition">
          <div class="text-lg mb-0.5">🎙️</div>
          <div class="text-sm font-semibold text-white">На совещании</div>
          <div class="text-[11px] text-cyan-200/70">Деловой и статусный</div>
        </button>

        <button type="button" data-style="gentle" onclick="selectStyle(this)"
          class="style-btn glass rounded-2xl p-3 text-left transition">
          <div class="text-lg mb-0.5">🌸</div>
          <div class="text-sm font-semibold text-white">Ласковый</div>
          <div class="text-[11px] text-cyan-200/70">Мягкий и тёплый</div>
        </button>

        <button type="button" data-style="adult" onclick="selectStyle(this)"
          class="style-btn glass rounded-2xl p-3 text-left transition">
          <div class="text-lg mb-0.5">👔</div>
          <div class="text-sm font-semibold text-white">Взрослый</div>
          <div class="text-[11px] text-cyan-200/70">Уверенный и зрелый</div>
        </button>

                <button type="button" data-style="rude" onclick="selectStyle(this)"
          class="style-btn glass rounded-2xl p-3 text-left transition">
          <div class="text-lg mb-0.5">⚡</div>
          <div class="text-sm font-semibold text-white">Грубый</div>
          <div class="text-[11px] text-cyan-200/70">Жёсткий и дерзкий</div>
        </button>
      </div>
    </div>

    <div class="glass rounded-2xl p-4 space-y-3">
      <label class="block text-xs font-semibold uppercase tracking-wider text-purple-300">
        Ваша обычная фраза
      </label>
      <textarea id="phraseInput" rows="3" placeholder="Например: Привет, давайте быстрее начнём..."
        class="w-full bg-slate-900/70 border border-blue-500/30 rounded-xl p-3 text-sm text-white placeholder-slate-400 focus:outline-none focus:border-cyan-400 resize-none"></textarea>

      <button id="generateBtn" onclick="generateSpeech()"
        class="w-full py-3.5 rounded-xl brand-gradient font-bold text-white shadow-lg shadow-purple-600/30 active:scale-95 transition flex items-center justify-center gap-2">
        <span>✨ Сделать красиво</span>
      </button>
    </div>

    <div id="resultsContainer" class="space-y-3 hidden">
      <h3 class="text-xs font-semibold uppercase tracking-wider text-cyan-300">Варианты для вас (нажмите, чтобы скопировать)</h3>
      <div id="variantsList" class="space-y-2.5"></div>
    </div>
  </section>

  <script>
    const tg = window.Telegram.WebApp;
    tg.expand();

    const userId = tg.initDataUnsafe?.user?.id || 123456789;
    let currentStyle = 'meeting';

    function pluralDays(n) {
      const mod10 = n % 10;
      const mod100 = n % 100;
      if (mod10 === 1 && mod100 !== 11) return `${n} день`;
      if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) return `${n} дня`;
      return `${n} дней`;
    }

    async function loadStatus() {
      const res = await fetch('/api/status', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ user_id: userId })
      });
      const data = await res.json();
      updateUI(data);
    }

    function updateUI(status) {
      const badge = document.getElementById('subBadge');
      const paywall = document.getElementById('paywallScreen');
      const app = document.getElementById('appScreen');

      if (status.active) {
        paywall.classList.add('hidden');
        app.classList.remove('hidden');
        if (status.is_admin) {
          badge.innerHTML = '👑 Админ • Безлимит';
          badge.className = 'px-3 py-1.5 rounded-xl text-xs font-semibold bg-purple-900/70 border border-purple-400/50 text-purple-200';
        } else {
          badge.innerHTML = `⏳ Осталось: ${pluralDays(status.days_left)}`;
          badge.className = 'px-3 py-1.5 rounded-xl text-xs font-semibold bg-cyan-950/80 border border-cyan-400/40 text-cyan-300';
        }
      } else {
        app.classList.add('hidden');
        paywall.classList.remove('hidden');
        badge.innerHTML = '🔒 Подписка истекла';
        badge.className = 'px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-800 border border-rose-500/40 text-rose-300';
      }
    }

    function selectStyle(btn) {
      document.querySelectorAll('.style-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      currentStyle = btn.dataset.style;
    }

    async function activatePromo() {
      const code = document.getElementById('promoInput').value;
      const msg = document.getElementById('promoMsg');
      const res = await fetch('/api/promo', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ user_id: userId, code })
      });

      if (res.ok) {
        msg.classList.add('hidden');
        loadStatus();
      } else {
        const err = await res.json();
        msg.textContent = err.detail || 'Ошибка кода';
        msg.className = 'text-xs text-rose-400 block';
      }
    }

    async function buySubscription() {
      const res = await fetch('/api/subscribe', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ user_id: userId })
      });
      const data = await res.json();
      updateUI(data);
    }

    async function generateSpeech() {
      const text = document.getElementById('phraseInput').value;
      if (!text.trim()) return;

      const btn = document.getElementById('generateBtn');
      btn.disabled = true;
      btn.innerHTML = '⏳ Подбираем красивые формулировки...';

      try {
        const res = await fetch('/api/generate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ user_id: userId, text, style: currentStyle })
        });
        const data = await res.json();

        if (!res.ok) {
          alert(data.detail || 'Ошибка генерации');
          return;
        }

        const list = document.getElementById('variantsList');
        list.innerHTML = '';
        data.variants.forEach(variant => {
          const card = document.createElement('div');
          card.className = 'glass rounded-2xl p-4 text-sm text-slate-100 border border-cyan-400/30 hover:border-purple-400 cursor-pointer transition active:scale-[0.98] flex justify-between items-start gap-3';
          card.innerHTML = `<span>${variant}</span><span class="text-xs text-cyan-300 shrink-0">📋</span>`;
          card.onclick = () => {
            navigator.clipboard.writeText(variant);
            card.querySelector('span:last-child').textContent = '✅';
            setTimeout(() => card.querySelector('span:last-child').textContent = '📋', 1500);
          };
          list.appendChild(card);
        });

        document.getElementById('resultsContainer').classList.remove('hidden');
      } finally {
        btn.disabled = false;
        btn.innerHTML = '✨ Сделать красиво';
      }
    }

    loadStatus();
  </script>
</body>
</html>
"""


@app.get("/")
async def serve_frontend():
    return HTMLResponse(content=HTML_PAGE)


@app.post("/api/status")
async def check_status(req: StatusRequest):
    return get_user_subscription(req.user_id)


@app.post("/api/promo")
async def apply_promo(req: PromoRequest):
    if req.code.strip() == ADMIN_CODE:
        users_db[req.user_id] = {"is_admin": True, "expires_at": None}
        return {"success": True, "message": "Админ-доступ активирован навсегда!"}
    raise HTTPException(status_code=400, detail="Неверный код доступа")


@app.post("/api/subscribe")
async def mock_subscribe(req: SubscribeRequest):
    users_db[req.user_id] = {
        "is_admin": False,
        "expires_at": datetime.now() + timedelta(days=30),
    }
    return get_user_subscription(req.user_id)


@app.post("/api/generate")
async def generate_phrases(req: GenerateRequest):
    sub = get_user_subscription(req.user_id)
    if not sub["active"]:
        raise HTTPException(status_code=403, detail="Требуется активная подписка")

    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Введите исходную фразу")

    style_prompts = {
        "gentle": "ласковый, мягкий, тёплый, доброжелательный и располагающий к себе",
        "adult": "взрослый, уверенный, зрелый, спокойный и с чувством собственного достоинства",
        "rude": "грубый, жёсткий, дерзкий и бескомпромиссный (без прямых матов, но максимально колко)",
        "meeting": "официально-деловой для важной конференции и совещания: дипломатичный, статусный, чёткий и вежливый",
    }

    chosen_style = style_prompts.get(req.style, style_prompts["meeting"])

    system_prompt = (
        f"Ты — эксперт по коммуникациям и риторике. Перефразируй фразу пользователя, "
        f"сделав речь красивой и выразительной. Стиль общения: {chosen_style}. "
        f"Дай ровно 3 разных варианта. Верни только список из 3 вариантов, разделённых символом '|||', "
        f"без нумерации, кавычек и лишних вступлений."
    )

    try:
        response = await ai_client.chat.completions.create(
            model="Qwen/Qwen2.5-72B-Instruct",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": req.text},
            ],
            temperature=0.8,
        )
        raw_text = response.choices[0].message.content or ""
        variants = [v.strip() for v in raw_text.split("|||") if v.strip()]
        return {"variants": variants[:4]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка генерации: {str(e)}")


async def main():
    import uvicorn

    port = int(os.getenv("PORT", 8000))
    config = uvicorn.Config(app, host="0.0.0.0", port=port, log_level="info")
    server = uvicorn.Server(config)

    if BOT_TOKEN:
        bot = Bot(token=BOT_TOKEN)
        dp = Dispatcher()

        @dp.message(CommandStart())
        async def cmd_start(message: types.Message):
            kb = InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text="✨ Открыть генератор речи",
                            web_app=WebAppInfo(url=WEBAPP_URL),
                        )
                    ]
                ]
            )
            await message.answer(
                "Привет! Нажми кнопку ниже, чтобы открыть приложение и превращать обычные фразы в красивую речь для конференций и переговоров.",
                reply_markup=kb,
            )

        await asyncio.gather(server.serve(), dp.start_polling(bot))
    else:
        await server.serve()


if __name__ == "__main__":
    asyncio.run(main())
