import {review} from './review-core.js';

const copy = JSON.parse(document.getElementById('ui-copy')?.textContent || '{}');
const input = document.getElementById('observations');
if (input) {
  const form = document.getElementById('review-form');
  const notice = document.getElementById('review-notice');
  const result = document.getElementById('review-result');
  const output = document.getElementById('findings');
  const exportButton = document.getElementById('export-report');
  const reportDetails = document.getElementById('report-json');
  const reportText = document.getElementById('report-json-content');
  let currentReport = null;

  function invalidate() {
    currentReport = null;
    exportButton.disabled = true;
    result.hidden = true;
    reportDetails.hidden = true;
    reportText.textContent = '';
    notice.textContent = copy.ready || 'Ready to check. Review the evidence in each observation.';
    notice.dataset.state = 'ready';
  }
  input.addEventListener('input', invalidate);
  for (const button of document.querySelectorAll('[data-fixture]')) {
    button.addEventListener('click', async () => {
      try {
        const response = await fetch(new URL(`../examples/${button.dataset.fixture}.json`, import.meta.url));
        if (!response.ok) throw new Error('Example could not be loaded. Please reload the page.');
        input.value = JSON.stringify(await response.json(), null, 2);
        invalidate();
        notice.textContent = copy.loaded || (button.dataset.fixture === 'pass'
          ? 'Matching example loaded. Run the review to compare its recorded evidence.'
          : 'Stale-source example loaded. It includes two deliberate mismatches.');
      } catch (error) {
        notice.textContent = copy.invalid || error.message;
        notice.dataset.state = 'error';
      }
    });
  }
  form.addEventListener('submit', event => {
    event.preventDefault();
    invalidate();
    output.replaceChildren();
    try {
      const text = input.value;
      if (text.length > 160000) throw new Error('Use a smaller log: maximum 160,000 characters in the browser.');
      let data;
      try { data = JSON.parse(text); }
      catch { throw new Error('Invalid JSON. Check quotes, commas and brackets, then try again.'); }
      currentReport = review(data);
      const count = currentReport.mismatches.length;
      notice.dataset.state = count ? 'mismatch' : 'match';
      notice.textContent = copy.summary
        ? copy.summary.replace('{cases}', currentReport.cases).replace('{count}', count)
        : count
        ? `${currentReport.cases} ${copy.cases || 'cases reviewed'} · ${count} ${copy.differences || 'recorded mismatches found'}.`
        : `${currentReport.cases} ${copy.cases || 'cases reviewed'} · ${copy.match || 'Recorded fields match.'}`;
      for (const finding of currentReport.mismatches) {
        const row = document.createElement('tr');
        for (const field of ['case_id', 'field', 'expected', 'observed']) {
          const cell = document.createElement('td');
          cell.textContent = finding[field];
          row.append(cell);
        }
        output.append(row);
      }
      result.hidden = !count;
      reportText.textContent = JSON.stringify(currentReport, null, 2) + '\n';
      reportDetails.hidden = false;
      exportButton.disabled = false;
    } catch (error) {
      currentReport = null;
      notice.dataset.state = 'error';
      notice.textContent = copy.invalid || error.message;
    }
  });
  exportButton.addEventListener('click', () => {
    if (!currentReport) return;
    const objectUrl = URL.createObjectURL(new Blob([reportText.textContent], {type:'application/json'}));
    const anchor = document.createElement('a');
    anchor.href = objectUrl;
    anchor.download = 'chat-source-review.json';
    anchor.click();
    setTimeout(() => URL.revokeObjectURL(objectUrl), 1000);
  });
}

for (const button of document.querySelectorAll('[data-load-video]')) {
  button.addEventListener('click', () => {
    const frame = document.createElement('iframe');
    frame.src = 'https://www.youtube-nocookie.com/embed/iFA7TOIYJOc?rel=0';
    frame.title = copy.video || 'CloseNexa product overview';
    frame.allow = 'encrypted-media; picture-in-picture; fullscreen';
    frame.allowFullscreen = true;
    frame.referrerPolicy = 'strict-origin-when-cross-origin';
    button.closest('.video-placeholder').replaceWith(frame);
  });
}
