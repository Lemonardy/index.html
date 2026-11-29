import asyncio
import os
import re
from datetime import datetime, timedelta
from typing import Dict

import httpx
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
from pydantic import BaseModel

# --- НАСТРОЙКИ ---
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
      -webkit-tap-highlight-color: transparent;
    }
    html, body {
      margin: 0;
      padding: 0;
      background-color: #071324;
      color: #f8fafc;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      min-height: 100vh;
    }
    body {
      padding: 14px;
      display: flex;
      justify-content: center;
      align-items: flex-start;
    }
    .app-shell {
      width: 100%;
      max-width: 420px;
      background: linear-gradient(180deg, #0b2239 0%, #101b3d 50%, #1c1642 100%);
      border: 1.5px solid rgba(34, 211, 238, 0.28);
      border-radius: 44px;
      padding: 20px 18px 28px 18px;
      text-align: center;
    }
    .card-box {
      background: rgba(11, 28, 52, 0.85);
      border: 1px solid rgba(56, 189, 248, 0.25);
      border-radius: 36px;
      padding: 20px 16px;
    }
    .flat-btn {
      border: none;
      border-radius: 9999px;
      background: linear-gradient(90deg, #0891b2 0%, #2563eb 52%, #7c3aed 100%);
      color: #ffffff;
      font-weight: 700;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      width: 100%;
    }
    .flat-btn:active {
      opacity: 0.85;
    }
    .flat-btn:disabled {
      opacity: 0.55;
      cursor: not-allowed;
    }
    .secondary-pill {
      border-radius: 9999px;
      background: #0d2b45;
      border: 1px solid rgba(34, 211, 238, 0.35);
      color: #bae6fd;
      font-weight: 600;
      cursor: pointer;
    }
    .teal-input {
      -webkit-appearance: none;
      appearance: none;
      width: 100%;
      background-color: #0b2942 !important;
      color: #e0f2fe !important;
      border: 1.5px solid #0e7490;
      border-radius: 32px;
      padding: 14px 18px;
      font-size: 14px;
      line-height: 1.45;
      text-align: center;
      outline: none;
    }
    .teal-input::placeholder {
      color: #7dd3fc;
      opacity: 0.65;
      text-align: center;
    }
    .teal-input:focus {
      border-color: #22d3ee;
      background-color: #0e3250 !important;
    }
    .arrow-icon {
      display: inline-block;
      font-size: 36px;
      line-height: 1;
      font-weight: 800;
      color: #22d3ee;
      transition: transform 0.28s ease;
    }
    .arrow-icon.rotated {
      transform: rotate(180deg);
    }
    .style-option {
      width: 100%;
      border-radius: 9999px;
      background-color: #0d2c4a;
      border: 1px solid rgba(56, 189, 248, 0.3);
      padding: 12px 16px;
      color: #ffffff;
      text-align: center;
      cursor: pointer;
    }
    .style-option:active {
      background-color: #153e66;
      border-color: #22d3ee;
    }
    .answer-bubble {
      position: relative;
      background-color: #0d2b47;
      border: 1px solid rgba(34, 211, 238, 0.35);
      border-radius: 30px;
      padding: 20px 36px 18px 22px;
      text-align: center;
      color: #f0f9ff;
      font-size: 14px;
      line-height: 1.5;
      word-break: break-word;
    }
    .copy-mini-btn {
      position: absolute;
      top: 10px;
      right: 12px;
      width: 26px;
      height: 26px;
      border-radius: 9999px;
      background-color: #133c63;
      border: 1px solid rgba(34, 211, 238, 0.45);
      color: #67e8f9;
      font-size: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
    }
  </style>
</head>


<body>
  <div class="app-shell">

    <!-- Верхняя шапка -->
    <header class="mb-5">
      <div class="flex items-center justify-between gap-2 mb-3">
        <button id="navSubBtn" type="button" onclick="showPage('paywall')"
          class="secondary-pill px-4 py-2 text-xs">
          💎 Подписка
        </button>
        <div id="subBadge" class="secondary-pill px-4 py-2 text-xs">
          Загрузка...
        </div>
      </div>
      <h1 class="text-2xl font-extrabold text-cyan-300 m-0">Мастер Речи</h1>
      <p class="text-xs text-sky-200/75 mt-1 mb-0">Красивые формулировки для важных встреч</p>
    </header>

    <!-- СТРАНИЦА 1: ОПЛАТА И КОД ДОСТУПА -->
    <section id="paywallPage" style="display: none;" class="space-y-4">
      <div class="card-box space-y-4">
        <div class="w-14 h-14 mx-auto rounded-full bg-cyan-900/80 border border-cyan-400/40 flex items-center justify-center text-2xl">
          ⭐
        </div>
        <h2 class="text-lg font-bold text-white m-0">Подписка на месяц</h2>
        <p class="text-xs text-sky-100/80 leading-relaxed m-0">
          Оформите доступ на 30 дней, чтобы создавать красивые фразы для конференций, совещаний и общения.
        </p>

        <div class="rounded-full bg-cyan-950/90 border border-cyan-500/35 py-3 px-5">
          <div class="text-[11px] uppercase tracking-wider text-cyan-300 font-semibold">Тариф 30 дней</div>
          <div class="text-2xl font-extrabold text-white mt-0.5">59 ⭐</div>
        </div>

        <button id="payStarsBtn" type="button" onclick="payWithStars()" class="flat-btn py-3.5 text-sm">
          Оформить за 59 звёзд
        </button>

        <button id="backToAppBtn" type="button" onclick="showPage('app')"
          style="display: none;"
          class="secondary-pill w-full py-3 text-xs">
          ← Вернуться к генератору
        </button>
      </div>

      <div class="card-box space-y-3">
        <div class="text-xs font-bold uppercase tracking-wider text-purple-300">Есть код доступа?</div>
        <input id="promoInput" type="text" placeholder="Введите код..." class="teal-input" />
        <button id="promoBtn" type="button" onclick="activatePromo()" class="flat-btn py-3.5 text-sm">
          Войти по коду
        </button>
        <p id="promoMsg" style="display: none;" class="text-xs text-rose-400 m-0"></p>
      </div>
    </section>

    <!-- СТРАНИЦА 2: ГЕНЕРАТОР РЕЧИ -->
    <section id="appPage" style="display: none;" class="space-y-4">

      <!-- Выбор вида речи со стрелкой ^ -->
      <div class="card-box space-y-3">
        <div class="text-xs font-bold uppercase tracking-wider text-cyan-300">Вид речи</div>

        <button type="button" id="dropdownToggle" onclick="toggleStyleMenu()"
          class="secondary-pill w-full py-3 px-5 flex flex-col items-center justify-center">
          <span id="dropdownArrow" class="arrow-icon">^</span>
          <div id="selectedBadge" style="display: none;" class="flex items-center justify-center gap-2 mt-1">
            <span id="selectedStyleIcon" class="text-lg">🎙️</span>
            <span id="selectedStyleTitle" class="text-sm font-bold text-white">На совещании</span>
          </div>
        </button>

        <div id="styleMenu" style="display: none;" class="space-y-2 pt-1">
          <button type="button" onclick="chooseStyle('meeting', '🎙️', 'На совещании')" class="style-option">
            <div class="text-sm font-bold">🎙️ На совещании</div>
            <div class="text-[11px] text-cyan-200/80 mt-0.5">Деловой и статусный</div>
          </button>

          <button type="button" onclick="chooseStyle('gentle', '🌸', 'Ласковый')" class="style-option">
            <div class="text-sm font-bold">🌸 Ласковый</div>
            <div class="text-[11px] text-cyan-200/80 mt-0.5">Мягкий и тёплый</div>
          </button>

          <button type="button" onclick="chooseStyle('adult', '👔', 'Взрослый')" class="style-option">
            <div class="text-sm font-bold">👔 Взрослый</div>
            <div class="text-[11px] text-cyan-200/80 mt-0.5">Уверенный и зрелый</div>
          </button>

          <button type="button" onclick="chooseStyle('rude', '⚡', 'Грубый')" class="style-option">
            <div class="text-sm font-bold">⚡ Грубый</div>
            <div class="text-[11px] text-cyan-200/80 mt-0.5">Жёсткий и дерзкий</div>
          </button>
        </div>
      </div>

      <!-- Поле ввода фразы -->
      <div class="card-box space-y-3">
        <div class="text-xs font-bold uppercase tracking-wider text-purple-300">Ваша фраза</div>
        <textarea id="phraseInput" rows="3" placeholder="Напишите фразу здесь..." class="teal-input resize-none"></textarea>

        <button type="button" id="generateBtn" onclick="generateSpeech()" class="flat-btn py-3.5 text-sm">
          ✨ Сделать красиво
        </button>
      </div>

      <!-- Готовые варианты -->
      <div id="resultsContainer" style="display: none;" class="space-y-2.5">
        <div class="text-xs font-bold uppercase tracking-wider text-cyan-300">Готовые варианты</div>
        <div id="variantsList" class="space-y-2.5"></div>
      </div>

    </section>
  </div>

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

    function showPage(pageName) {
      const paywall = document.getElementById('paywallPage');
      const app = document.getElementById('appPage');
      const backBtn = document.getElementById('backToAppBtn');

      if (pageName === 'app' && hasAccess) {
        paywall.style.display = 'none';
        app.style.display = 'block';
      } else {
        app.style.display = 'none';
        paywall.style.display = 'block';
        backBtn.style.display = hasAccess ? 'block' : 'none';
      }
    }

    function toggleStyleMenu() {
      isMenuOpen = !isMenuOpen;
      const menu = document.getElementById('styleMenu');
      const arrow = document.getElementById('dropdownArrow');
      if (isMenuOpen) {
        menu.style.display = 'block';
        arrow.classList.add('rotated');
      } else {
        menu.style.display = 'none';
        arrow.classList.remove('rotated');
      }
    }

    function chooseStyle(styleKey, icon, title) {
      currentStyle = styleKey;
      document.getElementById('selectedStyleIcon').textContent = icon;
      document.getElementById('selectedStyleTitle').textContent = title;
      document.getElementById('selectedBadge').style.display = 'flex';

      isMenuOpen = false;
      document.getElementById('styleMenu').style.display = 'none';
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
          badge.textContent = '👑 Админ • Безлимит';
        } else {
          badge.textContent = '⏳ Осталось: ' + pluralDays(status.days_left);
        }
        showPage('app');
      } else {
        badge.textContent = '🔒 Нет подписки';
        showPage('paywall');
      }
    }

    async function activatePromo() {
      const input = document.getElementById('promoInput');
      const msg = document.getElementById('promoMsg');
      const btn = document.getElementById('promoBtn');
      const code = input.value.trim();

      if (!code) {
        msg.textContent = 'Введите код доступа';
        msg.style.display = 'block';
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
          msg.style.display = 'none';
          input.value = '';
          await loadStatus();
        } else {
          msg.textContent = data.detail || 'Неверный код';
          msg.style.display = 'block';
        }
      } catch (e) {
        msg.textContent = 'Ошибка соединения';
        msg.style.display = 'block';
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
        alert('Ошибка оплаты: ' + e.message);
      } finally {
        btn.disabled = false;
        btn.textContent = 'Оформить за 59 звёзд';
      }
    }

    function copyCleanText(text, btnEl) {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text);
      } else {
        const area = document.createElement('textarea');
        area.value = text;
        document.body.appendChild(area);
        area.select();
        document.execCommand('copy');
        document.body.removeChild(area);
      }
      btnEl.textContent = '✓';
      setTimeout(function() {
        btnEl.textContent = '⧉';
      }, 1500);
    }

    async function generateSpeech() {
      if (!hasAccess) {
        showPage('paywall');
        return;
      }

      const text = document.getElementById('phraseInput').value.trim();
      if (!text) return;

      const btn = document.getElementById('generateBtn');
      btn.disabled = true;
      btn.textContent = '⏳ Подбираем фразы...';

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

        data.variants.forEach(function(item) {
          const phrase = String(item).trim();
          if (!phrase) return;

          const card = document.createElement('div');
          card.className = 'answer-bubble';

          const textSpan = document.createElement('div');
          textSpan.textContent = phrase;

          const copyBtn = document.createElement('button');
          copyBtn.type = 'button';
          copyBtn.className = 'copy-mini-btn';
          copyBtn.textContent = '⧉';
          copyBtn.onclick = function() {
            copyCleanText(phrase, copyBtn);
          };

          card.appendChild(textSpan);
          card.appendChild(copyBtn);
          list.appendChild(card);
        });

        document.getElementById('resultsContainer').style.display = 'block';
      } catch (e) {
        alert('Ошибка соединения с сервером');
      } finally {
        btn.disabled = false;
        btn.textContent = '✨ Сделать красиво';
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
            description="Подписка на 30 дней за 59 звёзд для генерации красивой речи.",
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
        f"Ты — эксперт по коммуникациям и риторике. Перефразируй фразу пользователя на русском языке, "
        f"сделав речь красивой и выразительной. Стиль общения: {chosen_style}. "
        f"Дай ровно 3 разных варианта. Верни ТОЛЬКО сами 3 фразы, разделённые символом '|||', "
        f"без ссылок, без нумерации, без кавычек и без комментариев."
    )

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                "https://huggingface.co",
                headers={
                    "Authorization": f"Bearer {HF_TOKEN}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": "Qwen/Qwen2.5-72B-Instruct",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": req.text},
                    ],
                    "temperature": 0.8,
                },
            )
            if resp.status_code != 200:
                raise HTTPException(status_code=500, detail=f"Ошибка модели: {resp.text}")

            data = resp.json()
            raw_text = data["choices"][0]["message"]["content"]

        # Удаляем любые случайные ссылки из ответа нейросети
        clean_text = re.sub(r"https?://\S+", "", raw_text).strip()

        if "|||" in clean_text:
            variants = [v.strip() for v in clean_text.split("|||") if v.strip()]
        else:
            variants = [v.strip(" -•1234.") for v in clean_text.split("\n") if v.strip()]

        if not variants:
            raise ValueError("Пустой ответ от модели")

        return {"variants": variants[:4]}
    except HTTPException:
        raise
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
