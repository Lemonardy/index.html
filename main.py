<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>Party Pack</title>
<script src="https://telegram.org"></script>
<style>
  :root {
    --bg: #0f1115;
    --card: #181b22;
    --card2: #222631;
    --text: #f4f4f5;
    --hint: #9ca3af;
    --accent: #3b82f6;
    --grn: #10b981;
    --red: #ef4444;
  }
  * { box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; user-select: none; }
  html, body { max-width: 100%; overflow-x: hidden; margin: 0; padding: 14px 14px 82px; background: var(--bg); color: var(--text); }
  h2, h3 { text-align: center; margin: 0 0 12px; font-weight: 800; }
  .card { background: var(--card); border-radius: 18px; padding: 14px; margin-bottom: 12px; border: 1px solid #272b36; }
  .btn { background: linear-gradient(135deg, #3b82f6, #2563eb); color: #fff; border: none; border-radius: 12px; padding: 13px; font-size: 15px; font-weight: 700; width: 100%; cursor: pointer; margin-bottom: 8px; }
  .btn:disabled { opacity: 0.55; cursor: not-allowed; }
  .btn:active:not(:disabled) { transform: scale(0.97); }
  .btn-sec { background: #272b36; }
  .btn-red { background: linear-gradient(135deg, #ef4444, #dc2626); }
  .btn-grn { background: linear-gradient(135deg, #10b981, #059669); }
  .btn-gold { background: linear-gradient(135deg, #fbbf24, #d97706); color: #000; }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  .gcard { background: linear-gradient(145deg, #1c2029, #151820); border-radius: 16px; padding: 15px 10px; text-align: center; cursor: pointer; font-weight: 700; font-size: 14px; border: 1px solid #2a2f3d; }
  .gcard:active { transform: scale(0.96); border-color: var(--accent); }
  .g-ico { font-size: 26px; display: block; margin-bottom: 5px; }
  .bar { display: flex; flex-wrap: wrap; gap: 6px; justify-content: center; margin-bottom: 12px; }
  .chip { background: var(--card2); padding: 5px 11px; border-radius: 20px; font-size: 12px; font-weight: 600; border: 1px solid #2e3340; }
  .hidden { display: none !important; }
  .box { min-height: 120px; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; font-size: 18px; font-weight: 700; border-radius: 16px; padding: 16px; margin-bottom: 10px; background: var(--card); border: 1px solid #272b36; }
  .track { width: 100%; height: 28px; background: #272b36; border-radius: 14px; position: relative; margin: 16px 0; overflow: hidden; }
  .mark { position: absolute; top: 0; bottom: 0; width: 6px; background: #fff; left: 50%; transform: translateX(-50%); transition: left 0.1s; }
  .pgrid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; max-width: 260px; margin: 14px auto; }
  .pad { aspect-ratio: 1; background: #272b36; border-radius: 14px; }
  .pad.on { background: var(--grn); }
  .pad.err { background: var(--red); }
  .mgrid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; max-width: 300px; margin: 12px auto; }
  .mcell { aspect-ratio: 1; background: #272b36; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 22px; font-weight: bold; cursor: pointer; }
  .mcell.safe { background: #065f46; border: 1px solid #10b981; }
  .mcell.boom { background: #7f1d1d; border: 1px solid #ef4444; }
  .stats-row { display: flex; justify-content: space-between; align-items: center; font-size: 14px; font-weight: 700; margin-bottom: 8px; }
  .prog-bg { width: 100%; height: 9px; background: #272b36; border-radius: 6px; overflow: hidden; margin: 8px 0; }
  .prog-fill { height: 100%; background: linear-gradient(90deg, #10b981, #34d399); width: 0%; transition: width 0.3s; }
  .shop-item { display: flex; justify-content: space-between; align-items: center; padding: 10px 0; border-bottom: 1px solid #272b36; }
  .shop-item:last-child { border-bottom: none; }
  .top-row { display: flex; justify-content: space-between; align-items: center; padding: 9px 10px; border-radius: 12px; background: var(--card2); margin-bottom: 6px; font-size: 13px; }
  .ad-box { background: #161920; border: 1px dashed #3f4656; border-radius: 14px; padding: 11px; text-align: center; font-size: 12px; color: var(--hint); margin-top: 12px; cursor: pointer; }

  /* ВСПЛЫВАЮЩАЯ РЕКЛАМА (КАК В МОБИЛЬНЫХ ИГРАХ) */
  .ad-modal { position: fixed; inset: 0; background: rgba(0,0,0,0.88); z-index: 999; display: flex; align-items: center; justify-content: center; padding: 20px; }
  .ad-modal-card { background: #181b22; border: 1px solid #3f4656; border-radius: 20px; padding: 20px; max-width: 340px; width: 100%; text-align: center; }

  /* КОЛЁСА SVG */
  .wheel-wrap { position: relative; width: 240px; height: 240px; margin: 10px auto 14px; }
  .wheel-ptr { position: absolute; top: -12px; left: 50%; transform: translateX(-50%); font-size: 26px; z-index: 5; filter: drop-shadow(0 2px 4px #000); }
  .wheel-svg { width: 100%; height: 100%; border-radius: 50%; border: 4px solid #3f4656; transition: transform 3.3s cubic-bezier(0.15, 0.85, 0.2, 1); }
  .wheel-center { position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); width: 44px; height: 44px; background: #181b22; border-radius: 50%; border: 3px solid #fff; display: flex; align-items: center; justify-content: center; font-size: 18px; z-index: 4; }

  /* НИЖНЕЕ МЕНЮ */
  .nav-bar { position: fixed; bottom: 0; left: 0; right: 0; height: 66px; background: #14171f; border-top: 1px solid #262a36; display: grid; grid-template-columns: repeat(4, 1fr); z-index: 100; }
  .nav-item { display: flex; flex-direction: column; align-items: center; justify-content: center; color: var(--hint); font-size: 11px; font-weight: 600; cursor: pointer; gap: 3px; }
  .nav-item.active { color: #60a5fa; }
  .nav-ico { font-size: 20px; }
</style>
</head>
<body>

<div class="bar" id="playersBar">Загрузка...</div>

<!-- ВСПЛЫВАЮЩЕЕ ОКНО РЕКЛАМЫ -->
<div id="interstitial-ad" class="ad-modal hidden">
  <div class="ad-modal-card">
    <div style="font-size:11px; color:var(--hint); text-transform:uppercase; margin-bottom:8px;">Рекламная пауза</div>
    <div style="font-size:36px; margin-bottom:8px;">📢</div>
    <div style="font-size:17px; font-weight:800; margin-bottom:6px;">Здесь может быть ваш канал или бот!</div>
    <div style="font-size:13px; color:var(--hint); margin-bottom:14px;">
      Живая аудитория игроков каждый день. По вопросам размещения рекламы пиши: <b>@Tipo_Dim</b>
    </div>
    <button class="btn" onclick="openAdContact()">Написать @Tipo_Dim</button>
    <button class="btn btn-gold" style="font-size:13px; padding:10px;" onclick="closeInterstitial(); switchTab('shop');">👑 Убрать рекламу навсегда (VIP)</button>
    <button id="btn-close-ad" class="btn btn-sec" disabled onclick="closeInterstitial()">Закрыть через 3 с...</button>
  </div>
</div>

<!-- ВКЛАДКА 1: ИГРЫ -->
<div id="tab-games">
  <h3>🎮 Игры</h3>
  <div class="grid">
    <div class="gcard" onclick="tryOpenLocal('fanty')"><span class="g-ico">🎡</span>Колесо фантов</div>
    <div class="gcard" onclick="tryOpenLocal('5sec')"><span class="g-ico">⏱️</span>5 секунд</div>
    <div class="gcard" onclick="tryOpenLocal('danetki')"><span class="g-ico">🗣️</span>Данетки</div>
    <div class="gcard" onclick="tryOpenLocal('contact')"><span class="g-ico">🧠</span>Контакт</div>
    <div class="gcard" onclick="tryOpenLocal('mines')"><span class="g-ico">💣</span>Мины (Сапёр)</div>
    <div class="gcard" onclick="trySelectGame('nhie')"><span class="g-ico">🙈</span>Было / Не было</div>
    <div class="gcard" onclick="trySelectGame('reaction')"><span class="g-ico">⚡</span>Реакция</div>
    <div class="gcard" onclick="trySelectGame('tug')"><span class="g-ico">🪢</span>Канат</div>
    <div class="gcard" onclick="trySelectGame('timer')"><span class="g-ico">⏳</span>Таймер вслепую</div>
    <div class="gcard" onclick="trySelectGame('pat')"><span class="g-ico">🟩</span>Паттерн</div>
  </div>
  <div class="ad-box ad-slot" onclick="openAdContact()">
    📢 Реклама • Разместить свой канал или бота: <b>@Tipo_Dim</b>
  </div>
</div>

<!-- ВКЛАДКА 2: ТОП -->
<div id="tab-top" class="hidden">
  <h3>🏆 ТОП-10 игроков</h3>
  <div class="card" id="top-list">Загрузка рейтинга...</div>
</div>

<!-- ВКЛАДКА 3: СТАТУСЫ И БУСТЕРЫ -->
<div id="tab-shop" class="hidden">
  <h3>✨ Статусы и Бустеры</h3>
  <div class="card">
    <div class="shop-item">
      <div><b>⚡ 2X Кубки навсегда</b><br><span style="font-size:12px; color:var(--hint);">Двойные кубки во всех играх</span></div>
      <button id="btn-buy-x2" class="btn btn-gold" style="width:auto; padding:8px 14px; margin:0;" onclick="handleShop('x2')">5 ⭐</button>
    </div>
    <div class="shop-item">
      <div><b>🔥 Огонь</b><br><span style="font-size:12px; color:var(--hint);">Значок огня в чате и ТОПе</span></div>
      <button id="btn-title-fire" class="btn btn-gold" style="width:auto; padding:8px 14px; margin:0;" onclick="handleShop('fire')">35 ⭐</button>
    </div>
    <div class="shop-item">
      <div><b>💎 Алмаз</b><br><span style="font-size:12px; color:var(--hint);">Алмазный статус в ТОПе</span></div>
      <button id="btn-title-diamond" class="btn btn-gold" style="width:auto; padding:8px 14px; margin:0;" onclick="handleShop('diamond')">50 ⭐</button>
    </div>
    <div class="shop-item">
      <div><b>👑 VIP + Без рекламы</b><br><span style="font-size:12px; color:var(--hint);">Корона VIP + убирает всю рекламу</span></div>
      <button id="btn-title-vip" class="btn btn-gold" style="width:auto; padding:8px 14px; margin:0;" onclick="handleShop('vip')">99 ⭐</button>
    </div>
  </div>

    <div class="ad-box ad-slot" onclick="openAdContact()">
    📢 Рекламное место • Разместить свой канал или бота: <b>@Tipo_Dim</b><br>
    <span style="font-size:11px;">(Отключается с титулом 👑 VIP)</span>
  </div>
</div>

<!-- ВКЛАДКА 4: ПРОФИЛЬ -->
<div id="tab-profile" class="hidden">
  <h3>👤 Мой профиль</h3>
  <div class="card">
    <div class="stats-row">
      <span id="my-nick-display" style="font-size:17px;">👤 Игрок</span>
      <button class="btn btn-sec" style="width:auto; padding:6px 12px; font-size:12px; margin:0;" onclick="changeNick()">✏️ Сменить ник</button>
    </div>
    <div style="font-size:13px; color:var(--hint); margin-bottom:10px;" id="my-status-display">Статус: Обычный</div>
    <div class="stats-row" style="background:var(--card2); padding:10px; border-radius:12px;">
      <span id="my-cups">🏆 Кубки: 0</span>
      <span id="my-streak">🔥 Серия: 1 дн.</span>
    </div>
  </div>

  <!-- ЕЖЕДНЕВНАЯ РУЛЕТКА УДАЧИ -->
  <div class="card" style="text-align:center;">
    <div style="font-weight:700; font-size:15px; margin-bottom:4px;">🎡 Ежедневная рулетка удачи</div>
    <div class="wheel-wrap">
      <div class="wheel-ptr">🔻</div>
      <div id="daily-wheel-box" class="wheel-svg"></div>
      <div class="wheel-center">🎁</div>
    </div>
    <div id="spin-result" style="font-weight:700; font-size:14px; min-height:20px; margin-bottom:8px; color:#fbbf24;"></div>
    <button id="btn-spin" class="btn btn-gold" onclick="spinDailyWheel()">Крутить бесплатно!</button>
  </div>

  <!-- РЕФЕРАЛЬНАЯ СИСТЕМА -->
  <div class="card">
    <div class="stats-row">
      <span>🤝 Пригласи друга (+50 🏆)</span>
      <span id="my-refs" style="color:#60a5fa;">Друзей: 0</span>
    </div>
    <div style="font-size:12px; color:var(--hint); margin-bottom:8px;">
      Отправь ссылку другу — когда он запустит бота, вы оба получите по +50 кубков!
    </div>
    <div class="grid">
      <button class="btn" style="padding:10px; font-size:13px; margin:0;" onclick="inviteFriend()">📤 Отправить</button>
      <button class="btn btn-sec" style="padding:10px; font-size:13px; margin:0;" onclick="copyRefLink()">📋 Скопировать</button>
    </div>
  </div>

  <!-- ЕЖЕДНЕВНОЕ ЗАДАНИЕ -->
  <div class="card">
    <div style="font-weight:700; font-size:14px; margin-bottom:6px;">🎯 Ежедневное задание</div>
    <div style="font-size:13px;" id="daily-text">Загрузка...</div>
    <div class="prog-bg"><div class="prog-fill" id="daily-bar"></div></div>
    <button id="daily-claim-btn" class="btn btn-grn hidden" style="padding:10px; font-size:14px; margin-top:6px;" onclick="claimDaily()">Забрать награду +50 🏆</button>
  </div>

  <div class="ad-box ad-slot" onclick="openAdContact()">
    📢 Реклама • Разместить свой канал или бота: <b>@Tipo_Dim</b>
  </div>
</div>
<!-- КОЛЕСО ФАНТОВ -->
<div id="view-fanty" class="hidden">
  <h3>🎯 Колесо фантов</h3>
  <div class="wheel-wrap">
    <div class="wheel-ptr">🔻</div>
    <div id="fant-wheel-box" class="wheel-svg"></div>
    <div class="wheel-center">🎲</div>
  </div>
  <div class="box" id="fant-result" style="min-height:95px; font-size:16px;">Нажми «Крутить колесо», чтобы вытянуть фант!</div>
  <button class="btn btn-gold" id="btn-fant-spin" onclick="spinFantWheel()">🎯 Крутить колесо фантов</button>
  <button class="btn btn-sec" onclick="closeLocal()">← Назад к играм</button>
</div>

<!-- 5 СЕКУНД -->
<div id="view-5sec" class="hidden">
  <h3>⏱️ 5 секунд</h3>
  <div class="box" id="sec5-q">Нажми «Новое задание»</div>
  <div id="sec5-timer" style="text-align:center; font-size:34px; font-weight:800; margin-bottom:12px; color:#10b981;">5.0 с</div>
  <button class="btn btn-grn" onclick="start5Sec()">Новое задание + Старт 5 сек</button>
  <button class="btn btn-sec" onclick="closeLocal()">← Назад к играм</button>
</div>

<!-- ДАНЕТКИ -->
<div id="view-danetki" class="hidden">
  <h3>🗣️ Данетки</h3>
  <div class="card">
    <div style="font-size:12px; color:var(--hint); margin-bottom:6px;">Загадка (читай вслух):</div>
    <div id="dan-q" style="font-size:16px; font-weight:700; line-height:1.45;">Нажми «Следующая данетка»</div>
  </div>
  <button class="btn btn-sec" onclick="toggleDanAnswer()">👁️ Показать / Скрыть разгадку</button>
  <div id="dan-a-box" class="card hidden" style="border:1px solid #10b981;">
    <div style="font-size:12px; color:#10b981; margin-bottom:4px;">Разгадка (для ведущего):</div>
    <div id="dan-a" style="font-size:15px; line-height:1.4;"></div>
  </div>
  <button class="btn" onclick="nextDanetka()">Следующая данетка</button>
  <button class="btn btn-sec" onclick="closeLocal()">← Назад к играм</button>
</div>

<!-- КОНТАКТ -->
<div id="view-contact" class="hidden">
  <h3>🧠 Контакт</h3>
  <div class="box" id="cnt-word" style="font-size:26px; letter-spacing:5px; min-height:80px;">_ _ _ _ _</div>
  <div id="cnt-msg" style="text-align:center; font-weight:700; font-size:14px; min-height:22px; margin-bottom:4px;"></div>
  <div id="cnt-wrong" style="text-align:center; font-size:12px; color:#ef4444; margin-bottom:10px;"></div>
  <div style="display:flex; justify-content:center; gap:8px; margin-bottom:10px;">
    <input type="text" id="cnt-input" maxlength="16" placeholder="Буква..." style="width:140px; padding:11px; border-radius:12px; border:1px solid #3f4656; background:#181b22; color:#fff; font-size:16px; text-align:center; text-transform:uppercase;">
    <button class="btn btn-grn" style="width:auto; padding:0 16px; margin:0;" onclick="checkContactGuess()">ОК</button>
  </div>
  <div class="grid">
    <button class="btn btn-sec" onclick="revealHintLetter()">+ Подсказка</button>
    <button class="btn btn-sec" onclick="revealAllContact()">Сдаться</button>
  </div>
  <button class="btn" onclick="newContactWord()">Новое слово</button>
  <button class="btn btn-sec" onclick="closeLocal()">← Назад к играм</button>
</div>

<!-- МИНЫ -->
<div id="view-mines" class="hidden">
  <h3>💣 Мины (Сапёр)</h3>
  <div style="display:flex; gap:6px; margin-bottom:8px;">
    <button class="btn btn-sec" style="padding:8px; font-size:13px;" onclick="initMines(1)">1 мина</button>
    <button class="btn btn-sec" style="padding:8px; font-size:13px;" onclick="initMines(3)">3 мины</button>
    <button class="btn btn-sec" style="padding:8px; font-size:13px;" onclick="initMines(5)">5 мин</button>
    <button class="btn btn-sec" style="padding:8px; font-size:13px;" onclick="initMines(8)">8 мин</button>
  </div>
  <div id="mines-info" style="text-align:center; font-weight:700; margin-bottom:6px;">Мин: 3 | Банк раунда: 0 🏆</div>
  <div class="mgrid" id="mines-grid"></div>
  <button class="btn btn-grn" id="mines-cashout" onclick="cashoutMines()">💰 Забрать банк и завершить</button>
  <button class="btn btn-sec" onclick="closeLocal()">← Назад к играм</button>
</div>

<!-- БЫЛО / НЕ БЫЛО -->
<div id="view-nhie" class="hidden">
  <h3>🙈 Было / Не было</h3>
  <div class="box" id="nhie-question">Жми «Новый вопрос»</div>
  <div class="grid">
    <button id="btn-nhie-yes" class="btn btn-grn" onclick="voteNhie('Было 🙋‍♂️')">Было</button>
    <button id="btn-nhie-no" class="btn btn-red" onclick="voteNhie('Не было 🙅‍♂️')">Не было</button>
  </div>
  <div id="nhie-answers" class="card"></div>
  <button class="btn" onclick="nextNhie()">Новый вопрос</button>
  <button class="btn btn-sec" onclick="selectGame('hub')">← Назад к играм</button>
</div>

<!-- РЕАКЦИЯ -->
<div id="view-reaction" class="hidden">
  <h3>⚡ Дуэль на реакцию</h3>
  <div id="react-box" class="box" style="background:#ef4444;" onclick="tapReaction()">Жди зелёный...</div>
  <button class="btn" onclick="startReaction()">Старт раунда</button>
  <div id="react-log" class="card"></div>
  <button class="btn btn-sec" onclick="selectGame('hub')">← Назад к играм</button>
</div>

<!-- КАНАТ -->
<div id="view-tug" class="hidden">
  <h3>🪢 Перетягивание каната</h3>
  <div class="track"><div class="mark" id="rope-marker"></div></div>
  <div id="tug-status" style="text-align:center; font-weight:700; font-size:18px; margin-bottom:12px;">Позиция: 50%</div>
  <div class="grid" style="margin-bottom:10px;">
    <button class="btn" style="height:110px; font-size:19px;" onclick="pullRope(-4)">🔵 ТЯНУТЬ<br>(Синие)</button>
    <button class="btn btn-red" style="height:110px; font-size:19px;" onclick="pullRope(4)">🔴 ТЯНУТЬ<br>(Красные)</button>
  </div>
  <button class="btn btn-sec" onclick="resetRope()">Сбросить канат</button>
  <button class="btn btn-sec" onclick="selectGame('hub')">← Назад к играм</button>
</div>

<!-- ТАЙМЕР -->
<div id="view-timer" class="hidden">
  <h3>⏳ Таймер вслепую</h3>
  <div class="grid" style="grid-template-columns:1fr 1fr 1fr;">
    <button class="btn btn-sec" onclick="setTimerGoal(5)">5 с</button>
    <button class="btn btn-sec" onclick="setTimerGoal(10)">10 с</button>
    <button class="btn btn-sec" onclick="setTimerGoal(15)">15 с</button>
  </div>
  <div class="box" id="timer-display">Цель: 10.00 сек</div>
  <button class="btn btn-grn" id="timer-btn" onclick="toggleBlindTimer()">Старт</button>
  <div id="timer-log" class="card"></div>
  <button class="btn btn-sec" onclick="selectGame('hub')">← Назад к играм</button>
</div>

<!-- ПАТТЕРН -->
<div id="view-pat" class="hidden">
  <h3>🟩 Запомни паттерн</h3>
  <div id="pattern-status" style="text-align:center; font-weight:700;">Уровень: 1</div>
  <div class="pgrid">
    <div class="pad" data-idx="0" onclick="tapPad(0)"></div>
    <div class="pad" data-idx="1" onclick="tapPad(1)"></div>
    <div class="pad" data-idx="2" onclick="tapPad(2)"></div>
    <div class="pad" data-idx="3" onclick="tapPad(3)"></div>
    <div class="pad" data-idx="4" onclick="tapPad(4)"></div>
    <div class="pad" data-idx="5" onclick="tapPad(5)"></div>
    <div class="pad" data-idx="6" onclick="tapPad(6)"></div>
    <div class="pad" data-idx="7" onclick="tapPad(7)"></div>
    <div class="pad" data-idx="8" onclick="tapPad(8)"></div>
  </div>
  <button class="btn" onclick="startPatternGame()">Заново</button>
  <button class="btn btn-sec" onclick="selectGame('hub')">← Назад к играм</button>
</div>

<div class="nav-bar">
  <div class="nav-item active" id="nav-games" onclick="switchTab('games')"><span class="nav-ico">🎮</span>Игры</div>
  <div class="nav-item" id="nav-top" onclick="switchTab('top')"><span class="nav-ico">🏆</span>ТОП</div>
  <div class="nav-item" id="nav-shop" onclick="switchTab('shop')"><span class="nav-ico">✨</span>Статусы</div>
  <div class="nav-item" id="nav-profile" onclick="switchTab('profile')"><span class="nav-ico">👤</span>Профиль</div>
</div>
<script>
const tg = window.Telegram && window.Telegram.WebApp;
if (tg) tg.expand();

const room = new URLSearchParams(location.search).get('room') || 'default';
let storedId = localStorage.getItem('pp_uid');
if (!storedId) {
  storedId = 'dev_' + Math.floor(Math.random() * 10000000);
  localStorage.setItem('pp_uid', storedId);
}
const tgUser = tg && tg.initDataUnsafe && tg.initDataUnsafe.user;
const uid = tgUser ? String(tgUser.id) : storedId;
let uname = localStorage.getItem('pp_uname') || (tgUser && tgUser.first_name) || 'Игрок';

let curG = '', lastS = '', seen = new Set(), myProfile = null, nhieVoted = false, localMode = false, activeTab = 'games';
let dailyDeg = 0, fantDeg = 0, nextSpinAt = 0, gameOpenCounter = 0, pendingAction = null;

function buildWheelSVG(labels, colors) {
  const n = labels.length;
  const step = 360 / n;
  const cx = 100, cy = 100, r = 98;
  let paths = '';
  for (let i = 0; i < n; i++) {
    const a1 = (i * step - 90) * Math.PI / 180;
    const a2 = ((i + 1) * step - 90) * Math.PI / 180;
    const x1 = cx + r * Math.cos(a1), y1 = cy + r * Math.sin(a1);
    const x2 = cx + r * Math.cos(a2), y2 = cy + r * Math.sin(a2);
    const midDeg = i * step + step / 2;
    const midRad = (midDeg - 90) * Math.PI / 180;
    const tx = cx + (r * 0.63) * Math.cos(midRad), ty = cy + (r * 0.63) * Math.sin(midRad);
    const rot = midDeg + 90;
    paths += '<path d="M100,100 L' + x1.toFixed(1) + ',' + y1.toFixed(1) + ' A98,98 0 0,1 ' + x2.toFixed(1) + ',' + y2.toFixed(1) + ' Z" fill="' + colors.at(i % colors.length) + '" stroke="#181b22" stroke-width="1.5"/>';
    paths += '<text x="' + tx.toFixed(1) + '" y="' + ty.toFixed(1) + '" fill="#fff" font-size="11" font-weight="800" text-anchor="middle" dominant-baseline="middle" transform="rotate(' + rot + ' ' + tx.toFixed(1) + ' ' + ty.toFixed(1) + ')">' + labels.at(i) + '</text>';
  }
  return '<svg viewBox="0 0 200 200" style="width:100%;height:100%;display:block;">' + paths + '</svg>';
}

document.getElementById('daily-wheel-box').innerHTML = buildWheelSVG(
  new Array('+15 🏆', '+30 🏆', '+50 🏆', '+10 🏆', '🔥 24ч', '+100 🏆'),
  new Array('#2563eb', '#059669', '#d97706', '#4f46e5', '#dc2626', '#db2777')
);
document.getElementById('fant-wheel-box').innerHTML = buildWheelSVG(
  new Array('Комплимент', 'Акцент', 'Танец', 'Фото', 'Животное', 'Звонок', 'Приседания', 'История', 'Да/Нет', 'Песня', 'Прозвище', 'Места'),
  new Array('#0284c7', '#7c3aed', '#e11d48', '#ea580c', '#16a34a', '#0d9488')
);

const TABS = new Array('games', 'top', 'shop', 'profile');
const GAME_VIEWS = new Array('fanty','5sec','danetki','contact','mines','nhie','reaction','tug','timer','pat');

function switchTab(tab) {
  activeTab = tab;
  localMode = false;
  clearInterval(sec5Iv);
  GAME_VIEWS.forEach(v => document.getElementById('view-' + v).classList.add('hidden'));
  TABS.forEach(t => {
    document.getElementById('tab-' + t).classList.toggle('hidden', t !== tab);
    document.getElementById('nav-' + t).classList.toggle('active', t === tab);
  });
}

function openAdContact() {
  const link = 'https://t.me' + 'Tipo_Dim';
  if (tg && tg.openTelegramLink) tg.openTelegramLink(link);
  else window.open(link, '_blank');
}

function getRefUrl() {
  const botUser = (myProfile && myProfile.bot_username) || '';
  if (!botUser) return '';
  return 'https://t.me' + botUser + '?start=ref_' + uid;
}

function inviteFriend() {
  const refUrl = getRefUrl();
  if (!refUrl) { alert('Подожди секунду, бот загружается...'); return; }
  const text = encodeURIComponent('🔥 Залетай в Party Pack — 10 крутых игр для компании! Получи +50 кубков:');
  const shareLink = 'https://t.me' + encodeURIComponent(refUrl) + '&text=' + text;
  if (tg && tg.openTelegramLink) tg.openTelegramLink(shareLink);
  else window.open(shareLink, '_blank');
}

function copyRefLink() {
  const refUrl = getRefUrl();
  if (!refUrl) { alert('Подожди секунду, бот загружается...'); return; }
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(refUrl);
  }
  if (tg && tg.showAlert) tg.showAlert('Ссылка скопирована:\n' + refUrl);
  else alert('Ссылка скопирована:\n' + refUrl);
}

// Межстраничная реклама (каждое 4-е открытие игры, если нет VIP)
function shouldShowInterstitial(callback) {
  const hasVip = myProfile && myProfile.no_ads;
  gameOpenCounter++;
  if (!hasVip && gameOpenCounter % 4 === 0) {
    pendingAction = callback;
    const modal = document.getElementById('interstitial-ad');
    const closeBtn = document.getElementById('btn-close-ad');
    modal.classList.remove('hidden');
    closeBtn.disabled = true;
    let sec = 3;
    closeBtn.innerText = 'Закрыть через ' + sec + ' с...';
    const iv = setInterval(() => {
      sec--;
      if (sec <= 0) {
        clearInterval(iv);
        closeBtn.disabled = false;
        closeBtn.innerText = '✕ Закрыть рекламу';
      } else {
        closeBtn.innerText = 'Закрыть через ' + sec + ' с...';
      }
    }, 1000);
  } else {
    callback();
  }
}

function closeInterstitial() {
  document.getElementById('interstitial-ad').classList.add('hidden');
  if (pendingAction) {
    const fn = pendingAction;
    pendingAction = null;
    fn();
  }
}

function tryOpenLocal(id) {
  shouldShowInterstitial(() => openLocal(id));
}

function trySelectGame(g) {
  shouldShowInterstitial(() => selectGame(g));
}

setInterval(() => {
  const btn = document.getElementById('btn-spin');
  if (!btn || !nextSpinAt) return;
  const left = Math.floor(nextSpinAt - (Date.now() / 1000));
  if (left > 0) {
    btn.disabled = true;
    const h = String(Math.floor(left / 3600)).padStart(2, '0');
    const m = String(Math.floor((left % 3600) / 60)).padStart(2, '0');
    const s = String(left % 60).padStart(2, '0');
    btn.innerText = '⏳ Следующая через ' + h + ':' + m + ':' + s;
  } else {
    btn.disabled = false;
    btn.innerText = '🎡 Крутить бесплатно!';
  }
}, 1000);

async function spinDailyWheel() {
  const btn = document.getElementById('btn-spin');
  btn.disabled = true;
  try {
    const r = await fetch('/api/spin/' + uid);
    const res = await r.json();
    if (!res.ok) {
      document.getElementById('spin-result').innerText = res.error || 'Уже крутили сегодня!';
      return;
    }
    const step = 60;
    const targetCenter = res.prize.idx * step + step / 2;
    const neededMod = (360 - targetCenter + 360) % 360;
    const curMod = dailyDeg % 360;
    const delta = (neededMod - curMod + 360) % 360;
    dailyDeg += 1800 + delta;

    document.getElementById('daily-wheel-box').style.transform = 'rotate(' + dailyDeg + 'deg)';
    setTimeout(() => {
      nextSpinAt = res.next_spin_at;
      document.getElementById('spin-result').innerText = '🎉 Выпало: ' + res.prize.label + '!';
      if (tg && tg.HapticFeedback) tg.HapticFeedback.notificationOccurred('success');
      sync();
    }, 3400);
  } catch (e) {
    btn.disabled = false;
  }
}

function changeNick() {
  const val = prompt('Введи новый ник (до 16 символов):', myProfile ? myProfile.name : uname);
  if (val && val.trim()) {
    uname = val.trim().slice(0, 16);
    localStorage.setItem('pp_uname', uname);
    sync({ action: 'set_name', data: { name: uname } });
  }
}

function openLocal(id) {
  localMode = true;
  TABS.forEach(t => document.getElementById('tab-' + t).classList.add('hidden'));
  GAME_VIEWS.forEach(v => document.getElementById('view-' + v).classList.toggle('hidden', v !== id));
  if (id === 'danetki') nextDanetka();
  if (id === 'contact') newContactWord();
  if (id === 'mines') initMines(3);
}

function closeLocal() {
  switchTab('games');
}

async function sync(p) {
  p = p || {};
  try {
    const q = new URLSearchParams({
      user_id: uid, user_name: uname,
      action: p.action || '', game: p.game || 'hub',
      state: JSON.stringify(p.state || {}), data: JSON.stringify(p.data || {}), _t: Date.now()
    });
    const r = await fetch('/api/sync/' + room + '?' + q.toString());
    if (!r.ok) return;
    const d = await r.json();
    if (d.ok === false) return;
    render(d);
  } catch (e) {}
}

function render(d) {
  document.getElementById('playersBar').innerHTML = d.players.map(x => '<div class="chip">' + x.name + ' • ' + x.cups + '🏆</div>').join('');
  if (d.top) {
    const medals = new Array('🥇', '🥈', '🥉');
    document.getElementById('top-list').innerHTML = d.top.map((x, idx) => {
      const m = idx < 3 ? medals.at(idx) : ('<b>' + (idx + 1) + '.</b>');
      return '<div class="top-row"><span>' + m + ' ' + x.name + '</span><b>' + x.cups + ' 🏆</b></div>';
    }).join('');
  }
  if (d.profile) {
    myProfile = d.profile;
    nextSpinAt = myProfile.next_spin_at || 0;
    document.getElementById('my-nick-display').innerText = '👤 ' + myProfile.name;
    const stMap = { vip: '👑 VIP + Без рекламы', diamond: '💎 Алмаз', fire: '🔥 Огонь', '': 'Обычный (по кубкам)' };
    document.getElementById('my-status-display').innerText = 'Статус: ' + (stMap[myProfile.active_title] || 'Обычный') + (myProfile.x2_cups ? ' • ⚡2X Кубки' : '');
    document.getElementById('my-cups').innerText = '🏆 Кубки: ' + myProfile.cups;
    document.getElementById('my-streak').innerText = '🔥 Серия: ' + myProfile.streak + ' дн.';
    document.getElementById('my-refs').innerText = 'Друзей: ' + (myProfile.referrals || 0);

    const pr = Math.min(myProfile.daily_progress, myProfile.daily.goal);
    document.getElementById('daily-text').innerText = myProfile.daily.text + ' (' + pr + '/' + myProfile.daily.goal + ')';
    document.getElementById('daily-bar').style.width = Math.round((pr / myProfile.daily.goal) * 100) + '%';
    document.getElementById('daily-claim-btn').classList.toggle('hidden', !(pr >= myProfile.daily.goal && !myProfile.daily_claimed));

    document.querySelectorAll('.ad-slot').forEach(el => el.classList.toggle('hidden', !!myProfile.no_ads));

    const x2Btn = document.getElementById('btn-buy-x2');
    if (myProfile.x2_cups) {
      x2Btn.innerText = 'Куплено ✓';
      x2Btn.className = 'btn btn-grn';
      x2Btn.disabled = true;
    }
    x2Btn.style.width = 'auto';
    x2Btn.style.padding = '8px 14px';
    x2Btn.style.margin = '0';

    const prices = { fire: '35 ⭐', diamond: '50 ⭐', vip: '99 ⭐' };
    new Array('fire', 'diamond', 'vip').forEach(k => {
      const btn = document.getElementById('btn-title-' + k);
      if (myProfile.active_title === k) {
        btn.innerText = 'Надето ✓';
        btn.className = 'btn btn-grn';
      } else if (myProfile.owned_titles.includes(k)) {
        btn.innerText = 'Надеть';
        btn.className = 'btn btn-sec';
      } else {
        btn.innerText = prices[k];
        btn.className = 'btn btn-gold';
      }
      btn.style.width = 'auto';
      btn.style.padding = '8px 14px';
      btn.style.margin = '0';
    });
  }

  if (localMode) return;

  const st = JSON.stringify(d.state);
  if (d.game !== curG || st !== lastS) {
    curG = d.game;
    lastS = st;
    seen.clear();
    if (d.game === 'hub') {
      switchTab(activeTab);
    } else {
      TABS.forEach(t => document.getElementById('tab-' + t).classList.add('hidden'));
      GAME_VIEWS.forEach(v => document.getElementById('view-' + v).classList.toggle('hidden', v !== d.game));
      if (d.game === 'nhie') {
        nhieVoted = false;
        document.getElementById('btn-nhie-yes').disabled = false;
        document.getElementById('btn-nhie-no').disabled = false;
        if (d.state.q) {
          document.getElementById('nhie-question').innerText = d.state.q;
          document.getElementById('nhie-answers').innerHTML = '';
        }
      }
      if (d.game === 'pat') startPatternGame();
    }
  }
  const evs = d.events || new Array();
  evs.forEach(e => {
    if (!seen.has(e.id)) {
      seen.add(e.id);
      onEv(e.sender_name || 'Игрок', e);
    }
  });
}

setInterval(sync, 900);
sync();

function selectGame(g, s) {
  localMode = false;
  sync({ action: 'select_game', game: g, state: s || {} });
}

function sendEvent(data) {
  sync({ action: 'game_event', data: data });
}

function claimDaily() {
  sync({ action: 'claim_daily' });
}

function voteNhie(val) {
  if (nhieVoted) return;
  nhieVoted = true;
  document.getElementById('btn-nhie-yes').disabled = true;
  document.getElementById('btn-nhie-no').disabled = true;
  sendEvent({ sub: 'answer', val: val });
}

async function handleShop(key) {
  if (key !== 'x2' && myProfile && myProfile.owned_titles.includes(key)) {
    sync({ action: 'equip_title', data: { title: myProfile.active_title === key ? '' : key } });
    return;
  }
  try {
    const r = await fetch('/api/buy/' + uid + '/' + key);
    const res = await r.json();
    if (res.ok && res.link) {
      if (tg && tg.openInvoice) tg.openInvoice(res.link, status => { if (status === 'paid') sync(); });
      else if (tg && tg.openTelegramLink) tg.openTelegramLink(res.link);
      else window.open(res.link, '_blank');
    } else {
      alert('Ошибка счёта: ' + (res.error || 'проверь токен'));
    }
  } catch (e) {
    alert('Ошибка сети');
  }
}
// --- КОЛЕСО ФАНТОВ ---
const fantyList = new Array(
  'Сделай искренний комплимент каждому игроку в комнате!',
  'Говори с иностранным акцентом следующие 2 минуты!',
  'Станцуй любой танец 15 секунд без музыки!',
  'Покажи последнее фото в своей галерее (кроме скриншотов)!',
  'Изобрази любое животное без слов, чтобы остальные угадали!',
  'Позвони или запиши голосовое другу со словами «Я всё знаю!»',
  'Сделай 10 приседаний прямо сейчас!',
  'Расскажи самый смешной или неловкий случай из школы!',
  'Следующие 3 минуты отвечай на все вопросы только «Да» или «Нет»!',
  'Спой припев первой песни, которая придёт в голову!',
  'Придумай смешное прозвище соседу справа на всю игру!',
  'Поменяйся местами с игроком напротив!'
);
function spinFantWheel() {
  const btn = document.getElementById('btn-fant-spin');
  btn.disabled = true;
  document.getElementById('fant-result').innerText = '🌀 Колесо крутится...';
  const idx = Math.floor(Math.random() * fantyList.length);
  const step = 30;
  const targetCenter = idx * step + step / 2;
  const neededMod = (360 - targetCenter + 360) % 360;
  const curMod = fantDeg % 360;
  const delta = (neededMod - curMod + 360) % 360;
  fantDeg += 1800 + delta;

  document.getElementById('fant-wheel-box').style.transform = 'rotate(' + fantDeg + 'deg)';
  setTimeout(() => {
    document.getElementById('fant-result').innerText = '🎯 Твой фант:\n' + fantyList.at(idx);
    btn.disabled = false;
    if (tg && tg.HapticFeedback) tg.HapticFeedback.notificationOccurred('success');
  }, 3400);
}

// --- 5 СЕКУНД ---
const sec5Tasks = new Array(
  'Назови 3 породы собак', 'Назови 3 красных овоща или фрукта', 'Назови 3 причины опоздать на работу',
  'Назови 3 страны на букву И', 'Назови 3 марки японских машин', 'Назови 3 фильма про космос',
  'Назови 3 вещи, которые берут на пляж', 'Назови 3 блюда из картошки', 'Назови 3 музыкальных инструмента',
  'Назови 3 супергероя Marvel', 'Назови 3 столицы Европы', 'Назови 3 вещи в женской сумочке',
  'Назови 3 зимних вида спорта', 'Назови 3 предмета на букву К', 'Назови 3 способа согреться зимой'
);
let sec5Iv = null;
function start5Sec() {
  clearInterval(sec5Iv);
  document.getElementById('sec5-q').innerText = sec5Tasks.at(Math.floor(Math.random() * sec5Tasks.length));
  let left = 5.0;
  const el = document.getElementById('sec5-timer');
  el.style.color = '#10b981';
  el.innerText = left.toFixed(1) + ' с';
  sec5Iv = setInterval(() => {
    left -= 0.1;
    if (left <= 0) {
      clearInterval(sec5Iv); el.style.color = '#ef4444'; el.innerText = '⏰ ВРЕМЯ ВЫШЛО!';
      if (tg && tg.HapticFeedback) tg.HapticFeedback.notificationOccurred('error');
    } else el.innerText = left.toFixed(1) + ' с';
  }, 100);
}

// --- ДАНЕТКИ ---
const danetkiList = new Array(
  { q: 'Человек зашёл в бар и попросил стакан воды. Бармен достал ружьё и выстрелил в потолок. Человек сказал «Спасибо» и ушёл. Почему?', a: 'У человека была икота. Испугавшись выстрела, он перестал икать, и вода ему больше не понадобилась.' },
  { q: 'Женщина купила себе новые туфли, пошла в них на работу и в тот же вечер погибла. Кем она работала?', a: 'Она была ассистенткой метателя ножей в цирке. Каблуки оказались выше обычных, и нож попал в неё.' },
  { q: 'В пустыне нашли человека без одежды, со сломанной спичкой в руке. Вокруг ни следов, ни дорог. Что случилось?', a: 'Он летел на воздушном шаре, который начал падать. Пассажиры сбросили всю одежду, а затем тянули спички, кому прыгать.' },
  { q: 'Мужчина живёт на 15-м этаже. Утром он едет на лифте вниз, а вечером поднимается на лифте до 9-го этажа и дальше идёт пешком. Почему?', a: 'Он карлик и просто не дотягивается до кнопки 15-го этажа (дотягивается только до 9-го).' },
  { q: 'Двое сыграли 5 партий в шахматы. Каждый выиграл по 3 раза, ничьих не было. Как такое возможно?', a: 'Они играли не друг с другом, а с разными соперниками.' },
  { q: 'Человек толкнул свою машину к отелю и сразу понял, что он банкрот. Почему?', a: 'Он играл в настольную игру «Монополия».' },
  { q: 'Посреди леса нашли сгоревший дотла дом, а на верхушке обгоревшего дерева — тело человека в гидрокостюме и ластах. Откуда он там?', a: 'Пожарный самолёт зачерпнул воду из озера вместе с дайвером и сбросил её на лесной пожар.' }
);
let danIdx = 0;
function nextDanetka() {
  const item = danetkiList.at(danIdx % danetkiList.length); danIdx++;
  document.getElementById('dan-q').innerText = item.q;
  document.getElementById('dan-a').innerText = item.a;
  document.getElementById('dan-a-box').classList.add('hidden');
}
function toggleDanAnswer() { document.getElementById('dan-a-box').classList.toggle('hidden'); }

// --- КОНТАКТ ---
const contactWords = new Array(
  'КОСМОНАВТ', 'ХОЛОДИЛЬНИК', 'ТЕЛЕФОН', 'АПЕЛЬСИН', 'ВЕЛОСИПЕД', 'КРОКОДИЛ',
  'ЭЛЕКТРИЧЕСТВО', 'ЧЕМОДАН', 'ШОКОЛАД', 'ВЕРТОЛЕТ', 'БИБЛИОТЕКА', 'АКВАРИУМ',
  'ДИНОЗАВР', 'ПОДУШКА', 'КАРАНДАШ', 'МИКРОФОН', 'ПАРАШЮТ', 'СВЕТОФОР'
);
let cntSecret = '', cntGuessed = new Set(), cntWrong = new Array();

function newContactWord() {
  cntSecret = contactWords.at(Math.floor(Math.random() * contactWords.length));
  cntGuessed = new Set();
  cntGuessed.add(cntSecret.charAt(0));
  cntWrong = new Array();
  document.getElementById('cnt-msg').innerText = '';
  document.getElementById('cnt-wrong').innerText = '';
  document.getElementById('cnt-input').value = '';
  renderContactWord();
}

function renderContactWord() {
  let out = '', allDone = true;
  for (let i = 0; i < cntSecret.length; i++) {
    const ch = cntSecret.charAt(i);
    if (cntGuessed.has(ch)) out += ch + ' ';
    else { out += '_ '; allDone = false; }
  }
  document.getElementById('cnt-word').innerText = out.trim();
  if (allDone) {
    const m = document.getElementById('cnt-msg');
    m.style.color = '#10b981'; m.innerText = '🎉 СЛОВО ОТГАДАНО!';
  }
}

function checkContactGuess() {
  const inp = document.getElementById('cnt-input');
  const val = inp.value.trim().toUpperCase().replace('Ё', 'Е');
  inp.value = '';
  if (!val) return;
  const msg = document.getElementById('cnt-msg');
  if (val.length > 1) {
    if (val === cntSecret) {
      for (let i = 0; i < cntSecret.length; i++) cntGuessed.add(cntSecret.charAt(i));
      renderContactWord();
    } else { msg.style.color = '#ef4444'; msg.innerText = '❌ Неверное слово: ' + val; }
    return;
  }
  if (cntSecret.includes(val)) {
    cntGuessed.add(val); msg.style.color = '#10b981'; msg.innerText = '✅ Буква «' + val + '» есть!';
    renderContactWord();
  } else {
    msg.style.color = '#ef4444'; msg.innerText = '❌ Буквы «' + val + '» нет!';
    if (!cntWrong.includes(val)) cntWrong.push(val);
    document.getElementById('cnt-wrong').innerText = 'Мимо: ' + cntWrong.join(', ');
  }
}

function revealHintLetter() {
  for (let i = 0; i < cntSecret.length; i++) {
    const ch = cntSecret.charAt(i);
    if (!cntGuessed.has(ch)) { cntGuessed.add(ch); renderContactWord(); break; }
  }
}
function revealAllContact() {
  for (let i = 0; i < cntSecret.length; i++) cntGuessed.add(cntSecret.charAt(i));
  renderContactWord();
}

// --- МИНЫ ---
let minesCount = 3, minesBoard = new Array(), minesOver = false, minesBank = 0;
function initMines(cnt) {
  minesCount = cnt; minesOver = false; minesBank = 0;
  minesBoard = new Array(16).fill(0);
  let placed = 0;
  while (placed < cnt) {
    const r = Math.floor(Math.random() * 16);
    if (minesBoard.at(r) === 0) { minesBoard[r] = 1; placed++; }
  }
  document.getElementById('mines-info').innerText = 'Мин: ' + minesCount + ' | Банк раунда: 0 🏆';
  const grid = document.getElementById('mines-grid');
  grid.innerHTML = '';
  for (let i = 0; i < 16; i++) {
    const cell = document.createElement('div');
    cell.className = 'mcell'; cell.innerText = '❓';
    cell.onclick = () => clickMineCell(i, cell);
    grid.appendChild(cell);
  }
}
function clickMineCell(idx, cell) {
  if (minesOver || cell.dataset.open) return;
  cell.dataset.open = '1';
  if (minesBoard.at(idx) === 1) {
    minesOver = true; minesBank = 0; cell.className = 'mcell boom'; cell.innerText = '💥';
    document.getElementById('mines-info').innerText = '💥 БАБАХ! Банк сгорел!';
    if (tg && tg.HapticFeedback) tg.HapticFeedback.notificationOccurred('error');
  } else {
    minesBank += minesCount * 3; cell.className = 'mcell safe'; cell.innerText = '💎';
    document.getElementById('mines-info').innerText = 'Мин: ' + minesCount + ' | Банк: ' + minesBank + ' 🏆';
  }
}
function cashoutMines() {
  if (minesOver || minesBank === 0) return;
  minesOver = true;
  document.getElementById('mines-info').innerText = '💰 Вы забрали ' + minesBank + ' 🏆!';
  sendEvent({ sub: 'timer_res', res: 'Сапёр +' + minesBank + '🏆' });
  minesBank = 0;
}

// --- СЕТЕВЫЕ СОБЫТИЯ ---
function onEv(n, d) {
  if (d.sub === 'answer') document.getElementById('nhie-answers').innerHTML += '<div><b>' + n + ':</b> ' + d.val + '</div>';
  if (d.sub === 'react_start') runReactionCountdown(d.delay);
  if (d.sub === 'react_res') document.getElementById('react-log').innerHTML += '<div><b>' + n + ':</b> ' + d.time + '</div>';
  if (d.sub === 'tug_pull') { ropePos = Math.max(0, Math.min(100, ropePos + d.delta)); updateRopeUI(); }
  if (d.sub === 'tug_reset') { ropePos = 50; updateRopeUI(); }
  if (d.sub === 'timer_res') document.getElementById('timer-log').innerHTML += '<div><b>' + n + ':</b> ' + d.res + '</div>';
}

const nhieQuestions = new Array(
  'Засыпал в транспорте и проезжал свою остановку',
  'Отправлял голосовое или сообщение не в тот чат',
  'Притворялся, что занят в телефоне, чтобы ни с кем не здороваться',
  'Ел еду, упавшую на пол, по правилу пяти секунд',
  'Гуглил симптомы и ставил себе смертельный диагноз',
  'Забывал имя человека через 3 секунды после знакомства',
  'Смеялся над шуткой, которую вообще не понял',
  'Переписывался с человеком, сидя с ним в одной комнате',
  'Подглядывал в телефон соседа в метро или автобусе',
  'Ставил 10 будильников подряд и всё равно просыпал',
  'Уходил с вечеринки по-английски, ни с кем не попрощавшись',
  'Притворялся больным, чтобы не идти на учёбу или работу',
  'Случайно лайкал старую фотку человека, листая его профиль',
  'Танцевал и пел перед зеркалом, пока никого нет дома',
  'Разговаривал сам с собой вслух на улице',
  'Врезался в стеклянную дверь или витрину',
  'Отвечал «И тебе того же» на «Приятного аппетита»',
  'Искал телефон или очки, держа их в руках',
  'Заказывал доставку из соседнего дома, потому что лень выйти',
  'Смотрел весь сезон сериала за одну ночь до утра'
);

let nhiePool = new Array();
function nextNhie() {
  if (nhiePool.length === 0) nhiePool = nhieQuestions.slice();
  const idx = Math.floor(Math.random() * nhiePool.length);
  const q = nhiePool.at(idx);
  nhiePool.splice(idx, 1);
  selectGame('nhie', { q: q });
}

let reactState = 'idle', reactStartTime = 0, reactTimeout = null;
function startReaction() {
  document.getElementById('react-log').innerHTML = '';
  sendEvent({ sub: 'react_start', delay: 1500 + Math.floor(Math.random() * 3000) });
}
function runReactionCountdown(delay) {
  clearTimeout(reactTimeout);
  reactState = 'wait';
  const box = document.getElementById('react-box');
  box.style.background = '#ef4444';
  box.innerText = 'Жди зелёный...';
  reactTimeout = setTimeout(() => {
    reactState = 'go';
    reactStartTime = performance.now();
    box.style.background = '#10b981';
    box.innerText = 'ЖМИ!';
  }, delay);
}
function tapReaction() {
  const box = document.getElementById('react-box');
  if (reactState === 'wait') {
    clearTimeout(reactTimeout);
    reactState = 'idle';
    box.innerText = 'Фальстарт! ❌';
    sendEvent({ sub: 'react_res', time: 'Фальстарт ❌' });
  } else if (reactState === 'go') {
    const ms = Math.round(performance.now() - reactStartTime);
    reactState = 'idle';
    box.innerText = ms + ' мс ⚡';
    sendEvent({ sub: 'react_res', time: ms + ' мс' });
  }
}

let ropePos = 50;
function pullRope(delta) {
  if (ropePos > 0 && ropePos < 100) sendEvent({ sub: 'tug_pull', delta: delta });
}
function resetRope() {
  sendEvent({ sub: 'tug_reset' });
}
function updateRopeUI() {
  document.getElementById('rope-marker').style.left = ropePos + '%';
  document.getElementById('tug-status').innerText = ropePos <= 0
    ? '🏆 Победили Синие!'
    : (ropePos >= 100 ? '🏆 Победили Красные!' : 'Позиция: ' + ropePos + '%');
}

let timerGoal = 10, timerRunning = false, timerStart = 0;
function setTimerGoal(sec) {
  if (!timerRunning) {
    timerGoal = sec;
    document.getElementById('timer-display').innerText = 'Цель: ' + sec.toFixed(2) + ' сек';
  }
}
function toggleBlindTimer() {
  const btn = document.getElementById('timer-btn');
  const disp = document.getElementById('timer-display');
  if (!timerRunning) {
    timerRunning = true;
    timerStart = performance.now();
    disp.innerText = '⏳ Считай в уме...';
    btn.innerText = 'СТОП!';
    btn.className = 'btn btn-red';
  } else {
    timerRunning = false;
    const elapsed = (performance.now() - timerStart) / 1000;
    const diff = Math.abs(elapsed - timerGoal).toFixed(2);
    disp.innerText = elapsed.toFixed(2) + ' сек (ошибка: ' + diff + ' с)';
    btn.innerText = 'Старт';
    btn.className = 'btn btn-grn';
    sendEvent({ sub: 'timer_res', res: elapsed.toFixed(2) + 'с (отклонение ' + diff + 'с)' });
  }
}

let patternSeq = new Array(), userStep = 0, patternLocked = true;
function startPatternGame() {
  patternSeq = new Array();
  nextPatternLevel();
}
function nextPatternLevel() {
  patternLocked = true;
  userStep = 0;
  patternSeq.push(Math.floor(Math.random() * 9));
  document.getElementById('pattern-status').innerText = 'Уровень: ' + patternSeq.length + ' (Смотри)';
  let i = 0;
  const iv = setInterval(() => {
    flashPad(patternSeq.at(i), 'on');
    i++;
    if (i >= patternSeq.length) {
      clearInterval(iv);
      setTimeout(() => {
        patternLocked = false;
        document.getElementById('pattern-status').innerText = 'Уровень: ' + patternSeq.length + ' (Повторяй!)';
      }, 400);
    }
  }, 650);
}
function flashPad(idx, cls) {
  const pad = document.querySelector('.pad[data-idx="' + idx + '"]');
  if (pad) {
    pad.classList.add(cls);
    setTimeout(() => pad.classList.remove(cls), 350);
  }
}
function tapPad(idx) {
  if (patternLocked) return;
  if (idx === patternSeq.at(userStep)) {
    flashPad(idx, 'on');
    userStep++;
    if (userStep === patternSeq.length) {
      patternLocked = true;
      setTimeout(nextPatternLevel, 700);
    }
  } else {
    flashPad(idx, 'err');
    patternLocked = true;
    document.getElementById('pattern-status').innerText = 'Ошибка! Рекорд: ' + (patternSeq.length - 1);
  }
}
</script>
</body>
</html>
