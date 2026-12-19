(() => {
  const root = document.querySelector('.shifts');
  if (!root) return;

  const $ = selector => root.querySelector(selector);
  const week = root.dataset.view === 'week';
  const codes = JSON.parse(root.dataset.codes);
  const weekdays = '일월화수목금토';
  const status = $('.shifts-status');
  const grid = $('.shifts-grid');
  const buttons = root.querySelectorAll('[data-move]');
  // Work in calendar dates in Seoul, independent of the visitor's timezone.
  const seoul = new Intl.DateTimeFormat('sv-SE', {
    timeZone: 'Asia/Seoul', year: 'numeric', month: '2-digit', day: '2-digit'
  });
  const today = () => seoul.format(new Date());
  const key = date => date.toISOString().slice(0, 10);
  const dateAt = iso => new Date(iso + 'T00:00:00Z');
  const month = date => date.getUTCMonth() + 1;
  const number = date => date.getUTCDate();
  const plusDays = (date, days) => new Date(+date + days * 86400000);
  const monthStart = (date, delta) => new Date(Date.UTC(
    date.getUTCFullYear(), date.getUTCMonth() + delta, 1
  ));
  const short = date => month(date) + '월 ' + number(date) + '일';
  const label = date => short(date) + ' ' + weekdays[date.getUTCDay()] + '요일';
  const period = date => week ? plusDays(date, -date.getUTCDay()) : monthStart(date, 0);
  const move = (date, delta) => week ? plusDays(date, 7 * delta) : monthStart(date, delta);
  const compact = { '○휴': '시간 충족 휴무', '○4반': '4시간·반차', '상집': '상황·집중' };
  let shifts, first, last, start, lastToday;

  function info(iso) {
    const code = shifts[iso];
    if (!code) return { code: '–', title: '일정 미등록', kind: 'unset' };
    const [title, kind] = codes[code];
    return { code, title, kind };
  }

  function select(iso) {
    const { code, title, kind } = info(iso);
    for (const button of grid.querySelectorAll('button')) {
      button.setAttribute('aria-pressed', button.dataset.date === iso);
    }
    $('.shifts-detail').dataset.kind = kind;
    $('.shifts-stamp').textContent = code;
    $('.shifts-date').textContent = (iso === lastToday ? '오늘 · ' : '') + label(dateAt(iso));
    $('.shifts-label').textContent = title === code ? '원본 기호 ' + code : title;
    $('.shifts-year').textContent = iso.slice(0, 4);
  }

  function render(focusDate) {
    const end = plusDays(move(start, 1), -1);
    $('.shifts-period').textContent = week
      ? short(start) + ' – ' + short(end)
      : start.getUTCFullYear() + '년 ' + month(start) + '월';
    for (const button of buttons) {
      const delta = Number(button.dataset.move);
      const next = move(start, delta);
      button.disabled = delta !== 0 && (next < first || next > last);
    }
    grid.replaceChildren();
    for (let date = start; date <= end; date = plusDays(date, 1)) {
      const iso = key(date);
      const { code, title, kind } = info(iso);
      const cell = document.createElement('button');
      cell.type = 'button';
      cell.dataset.date = iso;
      cell.dataset.kind = kind;
      cell.dataset.day = date.getUTCDay();
      cell.setAttribute('aria-label', label(date) + ' ' + title);
      if (iso === lastToday) cell.setAttribute('aria-current', 'date');
      const day = document.createElement('span');
      day.textContent = number(date);
      const mark = document.createElement('b');
      mark.textContent = code;
      const caption = document.createElement('small');
      caption.textContent = compact[code] || (title === code ? '원본 기호' : title);
      cell.append(day, mark, caption);
      cell.addEventListener('click', () => select(iso));
      grid.append(cell);
    }
    select(focusDate);
  }

  function goToday() {
    lastToday = today();
    start = period(dateAt(lastToday));
    render(lastToday);
  }

  function display(data) {
    const dates = Object.keys(data.shifts).sort();
    if (!dates.length || dates.some(d => !Object.hasOwn(codes, data.shifts[d]))) {
      throw new Error('Invalid calendar');
    }
    shifts = data.shifts;
    const end = dateAt(dates.at(-1));
    const startDay = dateAt(dates[0]);
    const now = dateAt(today());
    first = period(startDay < now ? startDay : now);
    last = period(end > now ? end : now);
    if (!week) $('.shifts-through').textContent = end.getUTCFullYear() + '년 ' + short(end) + '까지 등록';
    $('.shifts-updated').textContent = data.updated.slice(0, 10).replaceAll('-', '.') +
      ' ' + data.updated.slice(11, 16) + ' 기준';
    if (Date.now() - Date.parse(data.updated) > 8 * 86400000) {
      status.textContent = '최근 갱신이 지연되고 있습니다. 아래 기준일을 확인해 주세요.';
    } else {
      status.hidden = true;
    }
    goToday();
    $('.shifts-body').hidden = false;
  }

  for (const button of buttons) {
    button.addEventListener('click', () => {
      const delta = Number(button.dataset.move);
      if (!delta) return goToday();
      start = move(start, delta);
      const end = plusDays(move(start, 1), -1);
      const next = Object.keys(shifts).sort().find(d => d >= key(start) && d <= key(end));
      render(period(dateAt(lastToday)).getTime() === +start ? lastToday : next || key(start));
    });
  }

  async function refresh() {
    try {
      const response = await fetch(root.dataset.url, { cache: 'no-store' });
      if (!response.ok) throw new Error();
      display(await response.json());
    } catch {
      status.hidden = false;
      status.textContent = '근무표를 불러오지 못했습니다. 잠시 후 다시 열어 주세요.';
    }
  }
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden && today() !== lastToday) refresh();
  });
  refresh();
})();
