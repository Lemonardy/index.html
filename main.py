import asyncio
import os
from datetime import datetime, timedelta
from typing import Dict

from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    LabeledPrice,
    PreCheckoutQuery,
    WebAppInfo,
)
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from openai import AsyncOpenAI
from pydantic import BaseModel

# --- НАСТРОЙКИ (ключи хранятся в Environment на Render!) ---
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
WEBAPP_URL = os.getenv("WEBAPP_URL", "")
HF_TOKEN = os.getenv("HF_TOKEN", "")
ADMIN_CODE = "5tipo_-AdmiN"
STARS_PRICE = 59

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

# Хранилище пользователей: {user_id: {"expires_at": datetime, "is_admin": bool}}
users_db: Dict[int, dict] = {}

bot = Bot(token=BOT_TOKEN) if BOT_TOKEN else None
dp = Dispatcher()


# --- МОДЕЛИ ДАННЫХ ---
class StatusRequest(BaseModel):
    user_id: int


class PromoRequest(BaseModel):
    user_id: int
    code: str


class InvoiceRequest(BaseModel):
    user_id: int


class GenerateRequest(BaseModel):
    user_id: int
    text: str
    style: str


# --- ЛОГИКА ПОДПИСКИ ---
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


def grant_monthly_subscription(user_id: int):
    now = datetime.now()
    current = users_db.get(user_id)
    if current and current.get("expires_at") and current["expires_at"] > now:
        new_expiry = current["expires_at"] + timedelta(days=30)
    else:
        new_expiry = now + timedelta(days=30)
    users_db[user_id] = {"is_admin": False, "expires_at": new_expiry}


# --- ИНТЕРФЕЙС MINI APP (2 ОТДЕЛЬНЫХ ЭКРАНА + ВЫПАДАЮЩИЙ СПИСОК + STARS) ---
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
      background: rgba(15, 23, 42, 0.72);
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
    .hidden-screen {
      display: none !important;
    }
  </style>
</head>
<body class="p-4 pb-10">

  <!-- Верхняя панель -->
  <header class="glass rounded-2xl p-3.5 mb-5 flex items-center justify-between shadow-lg">
    <div class="flex items-center gap-2.5">
      <button id="navSubBtn" onclick="openPaywallPage()"
        class="px-3 py-1.5 rounded-xl text-xs font-semibold bg-indigo-950/80 border border-purple-400/40 text-purple-200 active:scale-95 transition">
        💎 Подписка
      </button>
      <div>
        <h1 class="text-base font-bold brand-text leading-tight">SpeechFlow AI</h1>
        <p class="text-[11px] text-cyan-200/70">Красивая речь</p>
      </div>
    </div>
    <div id="subBadge" class="px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-800/90 border border-cyan-500/30 text-cyan-300">
      Проверка...
    </div>
  </header>

  <!-- СТРАНИЦА 1: ОПЛАТА ПОДПИСКИ (59 STARS) И КОД ДОСТУПА -->
  <main id="paywallScreen" class="space-y-4">
    <div class="glass rounded-3xl p-6 text-center space-y-4 shadow-xl">
      <div class="w-16 h-16 mx-auto rounded-2xl brand-gradient flex items-center justify-center text-3xl shadow-lg shadow-indigo-500/30">
        ⭐
      </div>
      <h2 class="text-2xl font-bold text-white">Подписка SpeechFlow AI</h2>
      <p class="text-sm text-slate-300 leading-relaxed">
        Получите полный доступ к генератору красивой, деловой и уверенной речи для конференций и важных переговоров.
      </p>

      <div class="p-4 rounded-2xl bg-gradient-to-r from-cyan-950/70 via-blue-950/70 to-purple-950/70 border border-purple-400/30">
        <div class="text-xs uppercase tracking-wider text-cyan-300 font-semibold">Тариф на 30 дней</div>
        <div class="text-3xl font-extrabold text-white mt-1">59 ⭐ <span class="text-xs font-normal text-slate-300">/ месяц</span></div>
      </div>

      <button id="payStarsBtn" onclick="payWithStars()"
        class="w-full py-3.5 rounded-2xl brand-gradient font-bold text-white shadow-lg shadow-blue-500/30 active:scale-95 transition">
        Оформить за 59 звёзд
      </button>

      <button id="backToAppBtn" onclick="openAppPage()"
        class="hidden-screen w-full py-2.5 rounded-xl bg-slate-800/80 border border-cyan-500/30 text-xs font-semibold text-cyan-300">
        ← Вернуться к генератору речи
      </button>
    </div>

    <!-- Ввод кода админа -->
    <div class="glass rounded-2xl p-4 space-y-3">
      <label class="block text-xs font-semibold text-purple-300 uppercase tracking-wider">Есть код доступа?</label>
      <div class="flex gap-2">
        <input id="promoInput" type="text" placeholder="Введите код..."
          class="flex-1 bg-slate-900/80 border border-indigo-500/30 rounded-xl px-3.5 py-2.5 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-cyan-400" />
        <button id="promoBtn" type="button" onclick="activatePromo()"
          class="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 active:scale-95 text-sm font-semibold text-white transition cursor-pointer">
          Войти
        </button>
      </div>
      <p id="promoMsg" class="text-xs text-rose-400 hidden-screen"></p>
    </div>
  </main>

  <!-- СТРАНИЦА 2: ГЕНЕРАТОР РЕЧИ (ТОЛЬКО С ПОДПИСКОЙ ИЛИ КОДОМ) -->
  <main id="appScreen" class="hidden-screen space-y-5">

    <!-- Выпадающий список выбора речи со стрелкой ^ -->
    <div class="relative">
      <label class="block text-xs font-semibold uppercase tracking-wider text-cyan-300 mb-2">
        Стиль речи
      </label>

      <button type="button" id="dropdownToggle" onclick="toggleStyleMenu()"
        class="w-full glass rounded-2xl p-3.5 flex items-center justify-between text-left border border-cyan-400/40 active:scale-[0.99] transition">
        <div class="flex items-center gap-3">
          <span id="selectedStyleIcon" class="text-2xl">🎙️</span>
          <div>
            <div id="selectedStyleTitle" class="text-sm font-bold text-white">На совещании</div>
            <div id="selectedStyleDesc" class="text-[11px] text-cyan-200/70">Деловой и статусный</div>
          </div>
        </div>
        <span id="dropdownArrow" class="text-cyan-300 font-bold text-lg transition-transform duration-200">^</span>
      </button>

      <!-- Раскрывающийся список вариантов -->
      <div id="styleMenu" class="hidden-screen mt-2 glass rounded-2xl p-2 space-y-1.5 border border-purple-400/40 shadow-2xl">
        <button type="button" onclick="chooseStyle('meeting', '🎙️', 'На совещании', 'Деловой и статусный')"
          class="w-full p-2.5 rounded-xl hover:bg-cyan-500/20 flex items-center gap-3 text-left transition">
          <span class="text-xl">🎙️</span>
          <div>
            <div class="text-sm font-semibold text-white">На совещании</div>
            <div class="text-[11px] text-cyan-200/70">Деловой и статусный</div>
          </div>
        </button>

        <button type="button" onclick="chooseStyle('gentle', '🌸', 'Ласковый', 'Мягкий и тёплый')"
          class="w-full p-2.5 rounded-xl hover:bg-cyan-500/20 flex items-center gap-3 text-left transition">
          <span class="text-xl">🌸</span>
          <div>
            <div class="text-sm font-semibold text-white">Ласковый</div>
            <div class="text-[11px] text-cyan-200/70">Мягкий и тёплый</div>
          </div>
        </button>

        <button type="button" onclick="chooseStyle('adult', '👔', 'Взрослый', 'Уверенный и зрелый')"
          class="w-full p-2.5 rounded-xl hover:bg-cyan-500/20 flex items-center gap-3 text-left transition">
          <span class="text-xl">👔</span>
          <div>
            <div class="text-sm font-semibold text-white">Взрослый</div>
            <div class="text-[11px] text-cyan-200/70">Уверенный и зрелый</div>
          </div>
        </button>

        <button type="button" onclick="chooseStyle('rude', '⚡', 'Грубый', 'Жёсткий и дерзкий')"
          class="w-full p-2.5 rounded-xl hover:bg-cyan-500/20 flex items-center gap-3 text-left transition">
          <span class="text-xl">⚡</span>
          <div>
            <div class="text-sm font-semibold text-white">Грубый</div>
            <div class="text-[11px] text-cyan-200/70">Жёсткий и дерзкий</div>
          </div>
        </button>
      </div>
    </div>

    <!-- Поле ввода текста -->
    <div class="glass rounded-2xl p-4 space-y-3">
      <label class="block text-xs font-semibold uppercase tracking-wider text-purple-300">
        Ваша обычная фраза
      </label>
      <textarea id="phraseInput" rows="3" placeholder="Например: Привет, давайте быстрее начнём..."
        class="w-full bg-slate-900/80 border border-blue-500/30 rounded-xl p-3 text-sm text-white placeholder-slate-400 focus:outline-none focus:border-cyan-400 resize-none"></textarea>

      <button type="button" id="generateBtn" onclick="generateSpeech()"
        class="w-full py-3.5 rounded-xl brand-gradient font-bold text-white shadow-lg shadow-purple-600/30 active:scale-95 transition flex items-center justify-center gap-2 cursor-pointer">
        <span>✨ Сделать красиво</span>
      </button>
    </div>

    <div id="resultsContainer" class="space-y-3 hidden-screen">
      <h3 class="text-xs font-semibold uppercase tracking-wider text-cyan-300">Варианты для вас (нажмите, чтобы скопировать)</h3>
      <div id="variantsList" class="space-y-2.5"></div>
    </div>
  </main>

  <script>
    const tg = window.Telegram ? window.Telegram.WebApp : null;
    if (tg) {
      tg.ready();
      tg.expand();
    }

    const userId = (tg && tg.initDataUnsafe && tg.initDataUnsafe.user && tg.initDataUnsafe.user.id) ? tg.initDataUnsafe.user.id : 123456789;
    let currentStyle = 'meeting';
    let hasAccess = false;
    let isMenuOpen = false;

    function pluralDays(n) {
      const mod10 = n % 10;
      const mod100 = n % 100;
      if (mod10 === 1 && mod100 !== 11) return n + ' день';
      if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) return n + ' дня';
      return n + ' дней';
    }

    function openPaywallPage() {
      document.getElementById('appScreen').classList.add('hidden-screen');
      document.getElementById('paywallScreen').classList.remove('hidden-screen');
      if (hasAccess) {
        document.getElementById('backToAppBtn').classList.remove('hidden-screen');
      } else {
        document.getElementById('backToAppBtn').classList.add('hidden-screen');
      }
    }

    function openAppPage() {
      if (!hasAccess) {
        openPaywallPage();
        return;
      }
      document.getElementById('paywallScreen').classList.add('hidden-screen');
      document.getElementById('appScreen').classList.remove('hidden-screen');
    }

    function toggleStyleMenu() {
      isMenuOpen = !isMenuOpen;
      const menu = document.getElementById('styleMenu');
      const arrow = document.getElementById('dropdownArrow');
      if (isMenuOpen) {
        menu.classList.remove('hidden-screen');
        arrow.style.transform = 'rotate(180deg)';
      } else {
        menu.classList.add('hidden-screen');
        arrow.style.transform = 'rotate(0deg)';
      }
    }

    function chooseStyle(styleKey, icon, title, desc) {
      currentStyle = styleKey;
      document.getElementById('selectedStyleIcon').textContent = icon;
      document.getElementById('selectedStyleTitle').textContent = title;
      document.getElementById('selectedStyleDesc').textContent = desc;
      isMenuOpen = false;
      document.getElementById('styleMenu').classList.add('hidden-screen');
      document.getElementById('dropdownArrow').style.transform = 'rotate(0deg)';
    }

    async function loadStatus() {
      try {
        const res = await fetch('/api/status', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ user_id: userId })
        });
        const status = await res.json();
        updateUI(status);
      } catch (e) {
        document.getElementById('subBadge').textContent = 'Ошибка сети';
      }
    }

    function updateUI(status) {
      const badge = document.getElementById('subBadge');
      hasAccess = Boolean(status.active);

      if (hasAccess) {
        if (status.is_admin) {
          badge.innerHTML = '👑 Админ • Безлимит';
          badge.className = 'px-3 py-1.5 rounded-xl text-xs font-semibold bg-purple-900/70 border border-purple-400/50 text-purple-200';
        } else {
          badge.innerHTML = '⏳ Осталось: ' + pluralDays(status.days_left);
          badge.className = 'px-3 py-1.5 rounded-xl text-xs font-semibold bg-cyan-950/80 border border-cyan-400/40 text-cyan-300';
        }
        openAppPage();
      } else {
        badge.innerHTML = '🔒 Нет подписки';
        badge.className = 'px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-800 border border-rose-500/40 text-rose-300';
        openPaywallPage();
      }
    }

    async function activatePromo() {
      const input = document.getElementById('promoInput');
      const msg = document.getElementById('promoMsg');
      const btn = document.getElementById('promoBtn');
      const code = input.value.trim();

      if (!code) {
        msg.textContent = 'Введите код доступа';
        msg.classList.remove('hidden-screen');
        return;
      }

      btn.disabled = true;
      btn.textContent = '...';

      try {
        const res = await fetch('/api/promo', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ user_id: userId, code: code })
        });
        const data = await res.json();

        if (res.ok) {
          msg.classList.add('hidden-screen');
          input.value = '';
          await loadStatus();
        } else {
          msg.textContent = data.detail || 'Неверный код';
          msg.classList.remove('hidden-screen');
        }
      } catch (e) {
        msg.textContent = 'Ошибка соединения с сервером';
        msg.classList.remove('hidden-screen');
      } finally {
        btn.disabled = false;
        btn.textContent = 'Войти';
      }
    }

    async function payWithStars() {
      const btn = document.getElementById('payStarsBtn');
      btn.disabled = true;
      btn.textContent = '⏳ Создаём счёт на 59 ⭐...';

      try {
        const res = await fetch('/api/create-invoice', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ user_id: userId })
        });
        const data = await res.json();

        if (!res.ok || !data.invoice_link) {
          alert(data.detail || 'Не удалось создать счёт. Откройте приложение внутри Telegram.');
          return;
        }

        if (tg && tg.openInvoice) {
          tg.openInvoice(data.invoice_link, async function(paymentStatus) {
            if (paymentStatus === 'paid') {
              await loadStatus();
            }
          });
        } else {
          alert('Оплата звёздами доступна только при открытии внутри Telegram!');
        }
      } catch (e) {
        alert('Ошибка при создании платежа');
      } finally {
        btn.disabled = false;
        btn.textContent = 'Оформить за 59 звёзд';
      }
    }

    async function payWithStars() {
      const btn = document.getElementById('payStarsBtn');
      btn.disabled = true;
      btn.textContent = '⏳ Создаём счёт на 59 ⭐...';

      try {
        const res = await fetch('/api/create-invoice', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ user_id: userId })
        });
        const data = await res.json();

        if (!res.ok || !data.invoice_link) {
          alert(data.detail || 'Не удалось создать счёт. Откройте приложение внутри Telegram.');
          return;
        }

        if (tg && tg.openInvoice) {
          tg.openInvoice(data.invoice_link, async function(paymentStatus) {
            if (paymentStatus === 'paid') {
              await loadStatus();
            }
          });
        } else {
          alert('Оплата звёздами доступна только при открытии внутри Telegram!');
        }
      } catch (e) {
        alert('Ошибка при создании платежа');
      } finally {
        btn.disabled = false;
        btn.textContent = 'Оформить за 59 звёзд';
      }
    }

    async function generateSpeech() {
      if (!hasAccess) {
        openPaywallPage();
        return;
      }

      const text = document.getElementById('phraseInput').value.trim();
      if (!text) return;

      const btn = document.getElementById('generateBtn');
      btn.disabled = true;
      btn.innerHTML = '⏳ Подбираем красивые формулировки...';

      try {
        const res = await fetch('/api/generate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ user_id: userId, text: text, style: currentStyle })
        });
        const data = await res.json();

        if (!res.ok) {
          alert(data.detail || 'Ошибка генерации');
          if (res.status === 403) await loadStatus();
          return;
        }

        const list = document.getElementById('variantsList');
        list.innerHTML = '';
        data.variants.forEach(function(variant) {
          const card = document.createElement('div');
          card.className = 'glass rounded-2xl p-4 text-sm text-slate-100 border border-cyan-400/30 hover:border-purple-400 cursor-pointer transition active:scale-[0.98] flex justify-between items-start gap-3';
          card.innerHTML = '<span>' + variant + '</span><span class="text-xs text-cyan-300 shrink-0">📋</span>';
          card.onclick = function() {
            navigator.clipboard.writeText(variant);
            card.querySelector('span:last-child').textContent = '✅';
            setTimeout(function() {
              card.querySelector('span:last-child').textContent = '📋';
            }, 1500);
          };
          list.appendChild(card);
        });

        document.getElementById('resultsContainer').classList.remove('hidden-screen');
      } catch (e) {
        alert('Ошибка соединения с сервером');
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


# --- API ЭНДПОИНТЫ ---
@app.api_route("/", methods=["GET", "HEAD"])
async def serve_frontend():
    return HTMLResponse(content=HTML_PAGE)


@app.post("/api/status")
async def check_status(req: StatusRequest):
    return get_user_subscription(req.user_id)


@app.post("/api/promo")
async def apply_promo(req: PromoRequest):
    if req.code.strip() == ADMIN_CODE:
        users_db[req.user_id] = {"is_admin": True, "expires_at": None}
        return {"success": True}
    raise HTTPException(status_code=400, detail="Неверный код доступа")


@app.post("/api/create-invoice")
async def create_stars_invoice(req: InvoiceRequest):
    if not bot:
        raise HTTPException(status_code=500, detail="Бот не настроен (нет BOT_TOKEN)")
    try:
        invoice_link = await bot.create_invoice_link(
            title="SpeechFlow AI — Подписка на 30 дней",
            description="Безлимитная генерация красивой речи для конференций, совещаний и общения на 1 месяц.",
            payload=f"sub_30d_{req.user_id}",
            currency="XTR",
            prices=[LabeledPrice(label="Подписка на 30 дней", amount=STARS_PRICE)],
        )
        return {"invoice_link": invoice_link}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка Telegram Stars: {str(e)}")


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


# --- ОБРАБОТЧИКИ БОТА И ОПЛАТЫ TELEGRAM STARS ---
@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✨ Открыть SpeechFlow AI",
                    web_app=WebAppInfo(url=WEBAPP_URL),
                )
            ]
        ]
    )
    await message.answer(
        "Привет! Нажми кнопку ниже, чтобы открыть SpeechFlow AI и превращать обычные фразы в красивую речь.",
        reply_markup=kb,
    )


@dp.pre_checkout_query()
async def process_pre_checkout(pre_checkout_query: PreCheckoutQuery):
    await pre_checkout_query.answer(ok=True)


@dp.message(F.successful_payment)
async def process_successful_payment(message: types.Message):
    user_id = message.from_user.id
    grant_monthly_subscription(user_id)
    await message.answer(
        "🎉 Оплата 59 ⭐ прошла успешно! Подписка на 30 дней активирована. Откройте приложение, чтобы начать."
    )


async def main():
    import uvicorn

    port = int(os.getenv("PORT", 8000))
    config = uvicorn.Config(app, host="0.0.0.0", port=port, log_level="info")
    server = uvicorn.Server(config)

    if bot:
        await asyncio.gather(server.serve(), dp.start_polling(bot))
    else:
        await server.serve()


if __name__ == "__main__":
    asyncio.run(main())

