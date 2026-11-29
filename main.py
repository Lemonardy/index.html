import asyncio
import json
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

# --- НАСТРОЙКИ (ключи хранятся в Environment на Render) ---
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

users_db: Dict[int, dict] = {}
bot = Bot(token=BOT_TOKEN) if BOT_TOKEN else None
dp = Dispatcher()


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


HTML_PAGE = """
<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>Мастер Речи</title>
  <script src="https://telegram.org"></script>
  <script src="https://tailwindcss.com"></script>
  <style>
    * {
      box-sizing: border-box;
    }
    body {
      background: radial-gradient(circle at top, #083344 0%, #0b1120 48%, #1e1b4b 100%);
      color: #f8fafc;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      min-height: 100vh;
      text-align: center;
    }
    .glass {
      background: rgba(15, 23, 42, 0.78);
      backdrop-filter: blur(18px);
      border: 1px solid rgba(56, 189, 248, 0.3);
      box-shadow: 0 12px 32px rgba(8, 145, 178, 0.14);
    }
    .brand-gradient {
      background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 50%, #8b5cf6 100%);
    }
    .brand-text {
      background: linear-gradient(90deg, #22d3ee, #60a5fa, #c084fc);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }
    .dark-field {
      background: linear-gradient(145deg, rgba(12, 24, 48, 0.95), rgba(28, 22, 64, 0.95)) !important;
      color: #f0f9ff !important;
      border: 1.5px solid rgba(56, 189, 248, 0.38);
      text-align: center;
      transition: all 0.25s ease;
    }
    .dark-field::placeholder {
      color: rgba(148, 163, 184, 0.65);
      text-align: center;
    }
    .dark-field:focus {
      outline: none;
      border-color: #22d3ee;
      box-shadow: 0 0 22px rgba(34, 211, 238, 0.3);
    }
    .pill-btn {
      border-radius: 9999px !important;
      transition: transform 0.15s ease, box-shadow 0.2s ease;
    }
    .pill-btn:active {
      transform: scale(0.96);
    }
    .arrow-icon {
      display: inline-block;
      font-size: 38px;
      line-height: 1;
      font-weight: 800;
      color: #22d3ee;
      transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
      transform: rotate(0deg);
    }
    .arrow-icon.rotated {
      transform: rotate(180deg);
    }
    .style-card {
      background: linear-gradient(135deg, rgba(6, 182, 212, 0.15), rgba(139, 92, 246, 0.2));
      border: 1px solid rgba(96, 165, 250, 0.35);
      border-radius: 9999px;
      transition: all 0.2s ease;
    }
    .style-card:active {
      background: linear-gradient(135deg, rgba(6, 182, 212, 0.4), rgba(139, 92, 246, 0.5));
      border-color: #22d3ee;
    }
    .result-card {
      position: relative;
      background: linear-gradient(145deg, rgba(14, 30, 58, 0.94), rgba(34, 24, 74, 0.94));
      border: 1.5px solid rgba(34, 211, 238, 0.4);
      border-radius: 28px;
      padding: 22px 38px 20px 24px;
      text-align: center;
      color: #ffffff;
      box-shadow: 0 8px 24px rgba(6, 182, 212, 0.15);
    }
    .copy-corner-btn {
      position: absolute;
      top: 10px;
      right: 12px;
      width: 30px;
      height: 30px;
      border-radius: 9999px;
      background: rgba(6, 182, 212, 0.2);
      border: 1px solid rgba(34, 211, 238, 0.45);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 13px;
      cursor: pointer;
    }
    .hidden-screen {
      display: none !important;
    }
  </style>
</head>
<body class="p-4 pb-12 max-w-md mx-auto text-center">

  <!-- Верхняя панель -->
  <header class="glass rounded-[32px] p-4 mb-6 flex flex-col items-center gap-2.5">
    <div class="w-full flex items-center justify-between gap-2">
      <button id="navSubBtn" type="button" onclick="openPaywallPage()"
        class="pill-btn px-4 py-2 text-xs font-bold bg-gradient-to-r from-cyan-950 to-purple-950 border border-cyan-400/45 text-cyan-200">
        💎 Подписка
      </button>
      <div id="subBadge" class="px-4 py-2 rounded-full text-xs font-bold bg-slate-900/95 border border-purple-400/45 text-cyan-300">
        Проверка...
      </div>
    </div>
    <div class="pt-1 text-center">
      <h1 class="text-2xl font-extrabold brand-text tracking-tight">Мастер Речи</h1>
      <p class="text-xs text-cyan-200/75 mt-0.5">Искусство красивых формулировок</p>
    </div>
  </header>

  <!-- СТРАНИЦА 1: ОПЛАТА ПОДПИСКИ (59 STARS) И КОД ДОСТУПА -->
  <main id="paywallScreen" class="space-y-5">
    <div class="glass rounded-[34px] p-6 text-center space-y-4">
      <div class="w-16 h-16 mx-auto rounded-full brand-gradient flex items-center justify-center text-3xl shadow-lg shadow-cyan-500/30">
        ⭐
      </div>
      <h2 class="text-xl font-bold text-white">Подписка на Мастер Речи</h2>
      <p class="text-sm text-slate-300 leading-relaxed">
        Превращайте обычные фразы в статусные, мягкие или яркие формулировки для конференций и важных встреч.
      </p>

      <div class="p-4 rounded-full bg-gradient-to-r from-cyan-950/85 via-blue-950/85 to-purple-950/85 border border-cyan-400/40">
        <div class="text-[11px] uppercase tracking-widest text-cyan-300 font-bold">Доступ на 30 дней</div>
        <div class="text-3xl font-extrabold text-white mt-0.5">59 ⭐ <span class="text-xs font-normal text-slate-300">/ месяц</span></div>
      </div>

      <button id="payStarsBtn" type="button" onclick="payWithStars()"
        class="pill-btn w-full py-4 brand-gradient font-bold text-white shadow-lg shadow-blue-500/35">
        Оформить за 59 звёзд
      </button>

      <button id="backToAppBtn" type="button" onclick="openAppPage()"
        class="hidden-screen pill-btn w-full py-3 bg-slate-900/90 border border-cyan-500/40 text-xs font-bold text-cyan-300">
        ← Вернуться к созданию фраз
      </button>
    </div>

    <!-- Ввод кода админа -->
    <div class="glass rounded-[34px] p-5 space-y-3 text-center">
      <label class="block text-xs font-bold text-purple-300 uppercase tracking-widest">Есть код доступа?</label>
      <input id="promoInput" type="text" placeholder="Введите секретный код..."
        class="dark-field w-full rounded-full px-5 py-3.5 text-sm" />
      <button id="promoBtn" type="button" onclick="activatePromo()"
        class="pill-btn w-full py-3.5 bg-gradient-to-r from-blue-600 to-purple-600 text-sm font-bold text-white shadow-md shadow-purple-500/30">
        Войти по коду
      </button>
      <p id="promoMsg" class="text-xs text-rose-400 hidden-screen"></p>
    </div>
  </main>

  <!-- СТРАНИЦА 2: ГЕНЕРАТОР РЕЧИ -->
     <!-- Выбор стиля речи: сначала большая стрелка ^, затем выбранный вид -->
    <div class="glass rounded-[34px] p-5 space-y-3 text-center">
      <div class="text-xs font-bold uppercase tracking-widest text-cyan-300">Вид речи</div>

      <button type="button" id="dropdownToggle" onclick="toggleStyleMenu()"
        class="pill-btn w-full py-3.5 px-6 bg-gradient-to-r from-cyan-950/90 via-blue-950/90 to-purple-950/90 border border-cyan-400/50 flex flex-col items-center justify-center shadow-lg">
        <span id="dropdownArrow" class="arrow-icon">^</span>
        <div id="selectedBadge" class="hidden-screen flex items-center justify-center gap-2 mt-1">
          <span id="selectedStyleIcon" class="text-xl">🎙️</span>
          <span id="selectedStyleTitle" class="text-sm font-bold text-white">На совещании</span>
        </div>
      </button>

      <!-- Раскрывающийся список с круглыми кнопками -->
      <div id="styleMenu" class="hidden-screen pt-2 space-y-2.5">
        <button type="button" onclick="chooseStyle('meeting', '🎙️', 'На совещании')"
          class="style-card w-full py-3 px-5 flex flex-col items-center justify-center text-center">
          <div class="flex items-center justify-center gap-2">
            <span class="text-xl">🎙️</span>
            <span class="text-sm font-bold text-white">На совещании</span>
          </div>
          <div class="text-[11px] text-cyan-200/80 mt-0.5">Деловой и статусный</div>
        </button>

        <button type="button" onclick="chooseStyle('gentle', '🌸', 'Ласковый')"
          class="style-card w-full py-3 px-5 flex flex-col items-center justify-center text-center">
          <div class="flex items-center justify-center gap-2">
            <span class="text-xl">🌸</span>
            <span class="text-sm font-bold text-white">Ласковый</span>
          </div>
          <div class="text-[11px] text-cyan-200/80 mt-0.5">Мягкий и тёплый</div>
        </button>

        <button type="button" onclick="chooseStyle('adult', '👔', 'Взрослый')"
          class="style-card w-full py-3 px-5 flex flex-col items-center justify-center text-center">
          <div class="flex items-center justify-center gap-2">
            <span class="text-xl">👔</span>
            <span class="text-sm font-bold text-white">Взрослый</span>
          </div>
          <div class="text-[11px] text-cyan-200/80 mt-0.5">Уверенный и зрелый</div>
        </button>

        <button type="button" onclick="chooseStyle('rude', '⚡', 'Грубый')"
          class="style-card w-full py-3 px-5 flex flex-col items-center justify-center text-center">
          <div class="flex items-center justify-center gap-2">
            <span class="text-xl">⚡</span>
            <span class="text-sm font-bold text-white">Грубый</span>
          </div>
          <div class="text-[11px] text-cyan-200/80 mt-0.5">Жёсткий и дерзкий</div>
        </button>
      </div>
    </div>

<!-- Поле ввода текста -->
    <div class="glass rounded-[34px] p-5 space-y-4 text-center">
      <label class="block text-xs font-bold uppercase tracking-widest text-purple-300">
        Ваша обычная фраза
      </label>
      <textarea id="phraseInput" rows="3" placeholder="Например: Привет, давайте быстрее начнём..."
        class="dark-field w-full rounded-[28px] p-4 text-sm resize-none"></textarea>

      <button type="button" id="generateBtn" onclick="generateSpeech()"
        class="pill-btn w-full py-4 brand-gradient font-bold text-white shadow-lg shadow-purple-600/35 flex items-center justify-center gap-2">
        <span>✨ Сделать красиво</span>
      </button>
    </div>

    <!-- Готовые варианты -->
    <div id="resultsContainer" class="space-y-3 hidden-screen text-center">
      <h3 class="text-xs font-bold uppercase tracking-widest text-cyan-300">
        Готовые варианты
      </h3>
      <div id="variantsList" class="space-y-3"></div>
    </div>
  </main>

  <script>
    const tg = (window.Telegram && window.Telegram.WebApp) ? window.Telegram.WebApp : null;
    if (tg) {
      tg.ready();
      tg.expand();
    }

    const userId = (tg && tg.initDataUnsafe && tg.initDataUnsafe.user && tg.initDataUnsafe.user.id)
      ? tg.initDataUnsafe.user.id
      : 123456789;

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
        arrow.classList.add('rotated');
      } else {
        menu.classList.add('hidden-screen');
        arrow.classList.remove('rotated');
      }
    }

    function chooseStyle(styleKey, icon, title) {
      currentStyle = styleKey;
      document.getElementById('selectedStyleIcon').textContent = icon;
      document.getElementById('selectedStyleTitle').textContent = title;
      document.getElementById('selectedBadge').classList.remove('hidden-screen');

      isMenuOpen = false;
      document.getElementById('styleMenu').classList.add('hidden-screen');
      document.getElementById('dropdownArrow').classList.remove('rotated');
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
          badge.className = 'px-4 py-2 rounded-full text-xs font-bold bg-purple-950/95 border border-purple-400/50 text-purple-200';
        } else {
          badge.innerHTML = '⏳ Осталось: ' + pluralDays(status.days_left);
          badge.className = 'px-4 py-2 rounded-full text-xs font-bold bg-cyan-950/95 border border-cyan-400/45 text-cyan-300';
        }
        openAppPage();
      } else {
        badge.innerHTML = '🔒 Нет подписки';
        badge.className = 'px-4 py-2 rounded-full text-xs font-bold bg-slate-900 border border-rose-500/45 text-rose-300';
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
      btn.textContent = 'Проверяем...';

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
        msg.textContent = 'Ошибка соединения';
        msg.classList.remove('hidden-screen');
      } finally {
        btn.disabled = false;
        btn.textContent = 'Войти по коду';
      }
    }

    async function payWithStars() {
      const btn = document.getElementById('payStarsBtn');
      btn.disabled = true;
      btn.textContent = '⏳ Открываем оплату 59 ⭐...';

      try {
        const res = await fetch('/api/create-invoice', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ user_id: userId })
        });
        const data = await res.json();

        if (!res.ok || !data.invoice_link) {
          alert(data.detail || 'Не удалось создать счёт на оплату');
          return;
        }

        if (tg && typeof tg.openInvoice === 'function') {
          tg.openInvoice(data.invoice_link, async function(paymentStatus) {
            if (paymentStatus === 'paid') {
              await loadStatus();
            }
          });
        } else if (tg && typeof tg.openTelegramLink === 'function') {
          tg.openTelegramLink(data.invoice_link);
        } else {
          window.location.href = data.invoice_link;
        }
      } catch (e) {
        alert('Ошибка при запуске оплаты: ' + e.message);
      } finally {
        btn.disabled = false;
        btn.textContent = 'Оформить за 59 звёзд';
      }
    }

    function copyOnlyText(textToCopy, btnEl) {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(textToCopy);
      } else {
        const tmp = document.createElement('textarea');
        tmp.value = textToCopy;
        document.body.appendChild(tmp);
        tmp.select();
        document.execCommand('copy');
        document.body.removeChild(tmp);
      }
      btnEl.textContent = '✅';
      setTimeout(function() {
        btnEl.textContent = '📋';
      }, 1500);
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
      btn.innerHTML = '⏳ Создаём красивые фразы...';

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
          const cleanPhrase = String(variant).trim();
          if (!cleanPhrase) return;

          const card = document.createElement('div');
          card.className = 'result-card';

          const textDiv = document.createElement('div');
          textDiv.className = 'text-sm font-medium text-white leading-relaxed text-center';
          textDiv.textContent = cleanPhrase;

          const copyBtn = document.createElement('button');
          copyBtn.type = 'button';
          copyBtn.className = 'copy-corner-btn';
          copyBtn.title = 'Скопировать';
          copyBtn.textContent = '📋';
          copyBtn.onclick = function(e) {
            e.stopPropagation();
            copyOnlyText(cleanPhrase, copyBtn);
          };

          card.appendChild(textDiv);
          card.appendChild(copyBtn);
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
            title="Мастер Речи — Подписка на 30 дней",
            description="Оформить подписку на 30 дней за 59 звёзд для генерации красивой речи.",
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
        f"Дай ровно 3 разных варианта на русском языке. Верни только список из 3 вариантов, "
        f"разделённых символом '|||', без нумерации, кавычек и лишних вступлений."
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

        raw_text = ""
        if isinstance(response, str):
            try:
                parsed = json.loads(response)
                raw_text = parsed.get("choices", [{}])[0].get("message", {}).get("content", response)
            except Exception:
                raw_text = response
        elif isinstance(response, dict):
            raw_text = response.get("choices", [{}])[0].get("message", {}).get("content", "")
        elif hasattr(response, "choices") and response.choices:
            raw_text = response.choices[0].message.content or ""

        if "|||" in raw_text:
            variants = [v.strip() for v in raw_text.split("|||") if v.strip()]
        else:
            variants = [v.strip(" -•1234.") for v in raw_text.split("\n") if v.strip()]

        if not variants:
            raise ValueError("Нейросеть вернула пустой ответ")

        return {"variants": variants[:4]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка генерации: {str(e)}")


@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✨ Открыть Мастер Речи",
                    web_app=WebAppInfo(url=WEBAPP_URL),
                )
            ]
        ]
    )
    await message.answer(
        "Привет! Нажми кнопку ниже, чтобы открыть Мастер Речи и превращать обычные фразы в красивые формулировки.",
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
