/**
 * Mumzworld Return Triage Agent — Frontend Logic
 * Handles form submission, result display, tab navigation, and eval dashboard.
 */

document.addEventListener('DOMContentLoaded', () => {
    // ─── Tab Navigation ───
    const navTabs = document.querySelectorAll('.nav-tab');
    const tabContents = document.querySelectorAll('.tab-content');

    navTabs.forEach(tab => {
        tab.addEventListener('click', () => {
            const target = tab.dataset.tab;
            navTabs.forEach(t => t.classList.remove('active'));
            tabContents.forEach(tc => tc.classList.remove('active'));
            tab.classList.add('active');
            document.getElementById(`tab-${target}`).classList.add('active');
        });
    });

    // ─── Language Toggle ───
    const langBtns = document.querySelectorAll('.lang-btn');
    const messageInput = document.getElementById('message-input');

    langBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            langBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            if (btn.dataset.lang === 'ar') {
                messageInput.dir = 'rtl';
                messageInput.placeholder = 'أدخل سبب الإرجاع هنا...';
            } else {
                messageInput.dir = 'ltr';
                messageInput.placeholder = "Enter the customer's return/refund message...";
            }
        });
    });

    // ─── Example Chips ───
    document.querySelectorAll('.chip').forEach(chip => {
        chip.addEventListener('click', () => {
            messageInput.value = chip.dataset.message;
            const cat = chip.dataset.cat;
            if (cat) document.getElementById('category-select').value = cat;

            // Auto-detect Arabic
            const isArabic = /[\u0600-\u06FF]/.test(chip.dataset.message);
            langBtns.forEach(b => b.classList.remove('active'));
            if (isArabic) {
                document.getElementById('lang-ar').classList.add('active');
                messageInput.dir = 'rtl';
            } else {
                document.getElementById('lang-en').classList.add('active');
                messageInput.dir = 'ltr';
            }
        });
    });

    // ─── Form Submission ───
    const form = document.getElementById('triage-form');
    const submitBtn = document.getElementById('submit-btn');

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const message = messageInput.value.trim();
        if (!message) return;

        const orderId = document.getElementById('order-id').value.trim() || null;
        const category = document.getElementById('category-select').value || null;

        // Show loading
        submitBtn.disabled = true;
        submitBtn.querySelector('.btn-text').style.display = 'none';
        submitBtn.querySelector('.btn-loader').style.display = 'flex';

        // Hide previous results
        document.getElementById('empty-state').style.display = 'none';
        document.getElementById('result-content').style.display = 'none';
        document.getElementById('error-state').style.display = 'none';

        try {
            const res = await fetch('/triage', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: message,
                    order_id: orderId,
                    product_category: category,
                }),
            });

            const data = await res.json();

            if (data.success && data.result) {
                displayResult(data);
            } else {
                showError(data.error || 'Unknown error occurred');
            }
        } catch (err) {
            showError(`Network error: ${err.message}`);
        } finally {
            submitBtn.disabled = false;
            submitBtn.querySelector('.btn-text').style.display = 'inline';
            submitBtn.querySelector('.btn-loader').style.display = 'none';
        }
    });

    function displayResult(data) {
        const r = data.result;
        const content = document.getElementById('result-content');
        content.style.display = 'block';

        // Meta badges
        document.getElementById('model-badge').textContent = data.model_used
            ? data.model_used.split('/').pop().split(':')[0]
            : 'unknown';
        document.getElementById('time-badge').textContent = `${Math.round(data.processing_time_ms)}ms`;

        // Decision badge
        const badge = document.getElementById('decision-badge');
        badge.textContent = r.decision.replace('_', ' ');
        badge.className = `decision-badge ${r.decision}`;

        // Confidence bar
        const conf = r.confidence;
        const bar = document.getElementById('confidence-bar');
        bar.style.width = `${conf * 100}%`;
        if (conf >= 0.7) bar.style.background = 'var(--success)';
        else if (conf >= 0.4) bar.style.background = 'var(--warning)';
        else bar.style.background = 'var(--danger)';
        document.getElementById('confidence-label').textContent = `${(conf * 100).toFixed(0)}%`;

        // Human review flag
        document.getElementById('human-review-flag').style.display =
            r.requires_human_review ? 'block' : 'none';

        // Details
        document.getElementById('reasoning-text').textContent = r.reasoning;
        document.getElementById('policy-text').textContent = r.policy_cited;
        
        const replyText = document.getElementById('reply-text');
        replyText.textContent = r.suggested_reply;
        // Set RTL for Arabic replies
        const replyBox = document.getElementById('reply-box');
        if (r.language_detected === 'ar') {
            replyBox.dir = 'rtl';
        } else {
            replyBox.dir = 'ltr';
        }

        // Language badge
        const langMap = { en: '🇺🇸 English', ar: '🇸🇦 Arabic', other: '🌐 Other' };
        document.getElementById('lang-detected').textContent = langMap[r.language_detected] || r.language_detected;

        // Scroll to result
        content.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    function showError(message) {
        document.getElementById('error-state').style.display = 'flex';
        document.getElementById('error-message').textContent = message;
    }

    // ─── Copy Reply ───
    document.getElementById('copy-reply').addEventListener('click', () => {
        const text = document.getElementById('reply-text').textContent;
        navigator.clipboard.writeText(text).then(() => {
            const btn = document.getElementById('copy-reply');
            btn.textContent = '✅';
            setTimeout(() => btn.textContent = '📋', 1500);
        });
    });

    // ─── Eval Runner ───
    const evalBtn = document.getElementById('run-evals-btn');
    evalBtn.addEventListener('click', async () => {
        evalBtn.disabled = true;
        evalBtn.querySelector('.btn-text').style.display = 'none';
        evalBtn.querySelector('.btn-loader').style.display = 'flex';

        try {
            const res = await fetch('/eval', { method: 'POST' });
            const data = await res.json();
            displayEvalResults(data);
        } catch (err) {
            document.getElementById('eval-results').innerHTML =
                `<div class="error-state"><p>Error: ${err.message}</p></div>`;
        } finally {
            evalBtn.disabled = false;
            evalBtn.querySelector('.btn-text').style.display = 'inline';
            evalBtn.querySelector('.btn-loader').style.display = 'none';
        }
    });

    function displayEvalResults(data) {
        // Summary
        const summary = document.getElementById('eval-summary');
        summary.style.display = 'grid';
        document.getElementById('eval-total').textContent = data.summary.total;
        document.getElementById('eval-passed').textContent = data.summary.passed;
        document.getElementById('eval-accuracy').textContent = `${data.summary.accuracy}%`;

        // Table
        const container = document.getElementById('eval-results');
        let html = `<table class="eval-table">
            <thead><tr>
                <th>Status</th><th>Test</th><th>Difficulty</th>
                <th>Expected</th><th>Actual</th><th>Confidence</th><th>Reasoning</th>
            </tr></thead><tbody>`;

        for (const r of data.results) {
            const status = r.passed
                ? '<span class="status-pass">✓ PASS</span>'
                : '<span class="status-fail">✗ FAIL</span>';
            const diff = `<span class="diff-badge diff-${r.difficulty}">${r.difficulty}</span>`;
            const reasoning = r.reasoning.length > 120
                ? r.reasoning.substring(0, 120) + '…'
                : r.reasoning;

            html += `<tr>
                <td>${status}</td>
                <td><strong>${r.test_id}</strong><br><small>${r.description}</small></td>
                <td>${diff}</td>
                <td>${r.expected_decision || r.expected}</td>
                <td>${r.actual_decision || r.actual}</td>
                <td>${typeof r.confidence === 'number' ? r.confidence.toFixed(2) : r.confidence}</td>
                <td><small>${reasoning}</small></td>
            </tr>`;
        }

        html += '</tbody></table>';
        container.innerHTML = html;
    }
});
