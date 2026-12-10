const form = document.getElementById('analysis-form');
const textInput = document.getElementById('text-input');
const contextInput = document.getElementById('context-input');
const textCount = document.getElementById('text-count');
const analyzeButton = document.getElementById('analyze-button');
const panels = {
  empty: document.getElementById('result-empty'),
  loading: document.getElementById('result-loading'),
  error: document.getElementById('result-error'),
  content: document.getElementById('result-content'),
};

function showPanel(name) {
  Object.entries(panels).forEach(([key, panel]) => { panel.hidden = key !== name; });
}

function updateCount() {
  textCount.textContent = `${textInput.value.length.toLocaleString('vi-VN')} / 5.000`;
}

function renderResult(result) {
  const label = document.getElementById('sentiment-label');
  label.textContent = result.label;
  label.dataset.sentiment = result.label;

  const score = document.getElementById('sentiment-score');
  score.textContent = result.score === null ? 'CHƯA ĐỦ DỮ KIỆN' : `ĐIỂM ${Number(result.score).toFixed(2)}`;

  const marker = document.getElementById('score-marker');
  marker.style.left = result.score === null ? '50%' : `${(Math.max(-1, Math.min(1, Number(result.score))) + 1) * 50}%`;
  marker.hidden = result.score === null;

  const meaningBlock = document.getElementById('meaning-block');
  const meaning = result.figurative_meaning?.trim();
  meaningBlock.hidden = !meaning;
  document.getElementById('figurative-meaning').textContent = meaning || '';
  document.getElementById('explanation').textContent = result.explanation;

  const evidenceBlock = document.getElementById('evidence-block');
  const evidenceList = document.getElementById('evidence-list');
  evidenceList.replaceChildren();
  for (const item of result.evidence || []) {
    const chip = document.createElement('span');
    chip.className = 'evidence-chip';
    chip.textContent = `“${item}”`;
    evidenceList.appendChild(chip);
  }
  evidenceBlock.hidden = evidenceList.childElementCount === 0;
  document.getElementById('context-prompt').hidden = !result.needs_context;
  showPanel('content');
}

textInput.addEventListener('input', updateCount);
document.querySelectorAll('.example-item').forEach((button) => {
  button.addEventListener('click', () => {
    textInput.value = button.dataset.text || '';
    contextInput.value = button.dataset.context || '';
    updateCount();
    textInput.focus();
    document.querySelector('.input-card').scrollIntoView({ behavior: 'smooth', block: 'start' });
  });
});

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const text = textInput.value.trim();
  if (!text) {
    textInput.focus();
    return;
  }

  analyzeButton.disabled = true;
  analyzeButton.querySelector('span').textContent = 'Đang phân tích...';
  showPanel('loading');

  try {
    const response = await fetch('/api/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, context: contextInput.value.trim() }),
    });
    const data = await response.json();
    if (!response.ok) {
      const detail = data.detail;
      throw new Error(typeof detail === 'string' ? detail : 'Dữ liệu chưa hợp lệ. Vui lòng kiểm tra lại.');
    }
    renderResult(data);
  } catch (error) {
    document.getElementById('error-message').textContent = error.message || 'Đã có lỗi kết nối. Vui lòng thử lại.';
    showPanel('error');
  } finally {
    analyzeButton.disabled = false;
    analyzeButton.querySelector('span').textContent = 'Phân tích cảm xúc';
  }
});

updateCount();
