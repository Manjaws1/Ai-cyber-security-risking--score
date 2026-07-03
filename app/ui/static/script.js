let chatSessionState = {};
let currentReportData = null;

document.getElementById('enter-app-btn')?.addEventListener('click', () => {
    document.getElementById('landing-page').classList.add('hidden');
    document.getElementById('app-container').classList.remove('hidden');
});

document.getElementById('start-chat-btn').addEventListener('click', async () => {
    const company = document.getElementById('company-name').value.trim();
    const industry = document.getElementById('industry').value.trim();
    const role = document.getElementById('user-role').value.trim();
    
    if (!company || !industry || !role) {
        alert("Please fill out all fields so we can tailor your assessment.");
        return;
    }

    document.getElementById('setup-form').classList.add('hidden');
    
    // Show large loading spinner for question generation
    const loadingEl = document.getElementById('loading');
    loadingEl.classList.remove('hidden');
    loadingEl.querySelector('p').innerText = "Agents generating tailored questions...";
    
    // Kick off chat with hidden setup payload
    const payload = JSON.stringify({ company, industry, role });
    await sendMessage(payload, true);
});

document.getElementById('send-btn').addEventListener('click', async () => {
    const input = document.getElementById('chat-input');
    const msg = input.value.trim();
    if (!msg) return;
    
    appendMessage(msg, 'user-msg');
    input.value = '';
    
    await sendMessage(msg);
});

document.getElementById('chat-input').addEventListener('keypress', (e) => {
    if (e.key === 'Enter') document.getElementById('send-btn').click();
});

async function sendMessage(message, isHidden = false) {
    const chatHistory = document.getElementById('chat-history');
    
    let loadingId = null;
    if (!isHidden) {
        // Add loading indicator only for standard chat messages
        loadingId = 'loading-' + Date.now();
        appendMessage('...', 'agent-msg', loadingId);
    }
    
    try {
        const res = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: message, session_state: chatSessionState })
        });
        const data = await res.json();
        
        // Remove loading UI
        if (isHidden) {
            document.getElementById('loading').classList.add('hidden');
            document.getElementById('chat-container').classList.remove('hidden');
        } else if (loadingId) {
            document.getElementById(loadingId).remove();
        }
        
        chatSessionState = data;
        appendMessage(data.reply, 'agent-msg', null, data.options);
        
        if (data.step === 'COMPLETE') {
            document.getElementById('chat-input').disabled = true;
            document.getElementById('send-btn').disabled = true;
            
            // Wait a moment for reading, then run assessment
            setTimeout(() => {
                runAssessment(data.data);
            }, 2000);
        } else if (data.step === 'INIT') {
            setTimeout(() => {
                resetApp();
            }, 1000);
        }
    } catch (e) {
        if (isHidden) {
            document.getElementById('loading').classList.add('hidden');
            document.getElementById('setup-form').classList.remove('hidden');
            alert("Error communicating with agent. Please try again.");
        } else if (loadingId) {
            document.getElementById(loadingId)?.remove();
            appendMessage("Error communicating with agent.", "agent-msg error");
        }
    }
}

function appendMessage(text, className, id=null, options=null) {
    const history = document.getElementById('chat-history');
    const div = document.createElement('div');
    div.className = `chat-msg ${className}`;
    div.innerHTML = text; // Changed to allow HTML formatting like bolding in REVIEW stage
    if (id) div.id = id;
    history.appendChild(div);
    
    // Render option buttons if provided
    if (options && options.length > 0) {
        const optsDiv = document.createElement('div');
        optsDiv.className = 'chat-options';
        options.forEach(opt => {
            const btn = document.createElement('button');
            btn.className = 'opt-btn glow-btn';
            btn.innerText = opt;
            btn.onclick = () => {
                // Remove all option buttons once an answer is chosen
                const allOpts = document.querySelectorAll('.chat-options');
                allOpts.forEach(el => el.remove());
                
                document.getElementById('chat-input').value = '';
                appendMessage(opt, 'user-msg');
                sendMessage(opt);
            };
            optsDiv.appendChild(btn);
        });
        history.appendChild(optsDiv);
    }
    
    history.scrollTop = history.scrollHeight;
}

async function runAssessment(customData) {
    const loading = document.getElementById('loading');
    const results = document.getElementById('results');
    const chatContainer = document.getElementById('chat-container');

    chatContainer.classList.add('hidden');
    loading.classList.remove('hidden');
    loading.querySelector('p').innerText = "Agents processing data...";

    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ human_feedback: null, custom_data: customData })
        });

        const data = await response.json();
        if (data.status === 'success') {
            displayResults(data, customData);
        } else {
            alert('Error running assessment.');
        }
    } catch (error) {
        alert('Failed to connect to the backend.');
    } finally {
        loading.classList.add('hidden');
        results.classList.remove('hidden');
    }
}

function displayResults(data, customData) {
    const risk = data.risk_results;
    
    document.getElementById('final-score').innerText = risk.final_score;
    
    const dial = document.querySelector('.score-dial');
    const degree = (risk.final_score / 100) * 360;
    let color = '#ef4444'; // Red for High Risk (Score < 40)
    if (risk.final_score >= 40) color = '#f59e0b'; // Amber for Medium Risk (Score 40-74)
    if (risk.final_score >= 75) color = '#10b981'; // Green for Low Risk (Score 75+)
    
    setTimeout(() => {
        dial.style.background = `conic-gradient(${color} ${degree}deg, var(--card-bg) 0%)`;
    }, 100);

    const classEl = document.getElementById('classification');
    classEl.innerText = risk.classification;
    classEl.className = 'classification'; 
    if (risk.final_score < 40) classEl.classList.add('class-high'); // Red
    else if (risk.final_score < 75) classEl.classList.add('class-medium'); // Amber
    else classEl.classList.add('class-low'); // Green

    document.getElementById('bar-vuln').style.width = `${(risk.components.vulnerability_risk / 70) * 100}%`;
    document.getElementById('bar-user').style.width = `${(risk.components.personnel_risk / 30) * 100}%`;
    document.getElementById('bar-control').style.width = `${Math.min(risk.components.control_gap, 100)}%`;

    document.getElementById('score-vuln').innerText = `${risk.components.vulnerability_risk} / 70`;
    document.getElementById('score-user').innerText = `${risk.components.personnel_risk} / 30`;
    document.getElementById('score-control').innerText = `${risk.components.control_gap} pts`;
    
    // Detailed Analysis
    document.getElementById('detailed-analysis').innerHTML = risk.detailed_analysis || "No detailed analysis provided.";

    const recList = document.getElementById('rec-list');
    recList.innerHTML = '';
    data.recommendations.forEach(rec => {
        const li = document.createElement('li');
        li.innerHTML = `<strong>[${rec.priority}]</strong> ${rec.text}`;
        recList.appendChild(li);
    });

    currentReportData = {
        qaHistory: customData.qa_history,
        risk: risk,
        recommendations: data.recommendations
    };
    
    const downloadBtn = document.getElementById('download-report-btn');
    if (downloadBtn) {
        if (risk.classification === 'Service Unavailable') {
            downloadBtn.style.display = 'none';
        } else {
            downloadBtn.style.display = 'inline-block';
        }
    }
}

document.getElementById('download-report-btn')?.addEventListener('click', () => {
    if (!currentReportData) return;
    
    let md = "# Security Risk Assessment Report\n\n";
    md += "## Footprint Discovery\n\n";
    currentReportData.qaHistory.forEach((qa, i) => {
        md += `**Q${i+1}: ${qa.question}**\n\n> A: ${qa.answer}\n\n`;
    });
    
    md += "## AI Evaluation & Analytics\n\n";
    md += `- **Final Score:** ${currentReportData.risk.final_score} / 100\n`;
    md += `- **Classification:** ${currentReportData.risk.classification}\n\n`;
    
    md += "### Component Breakdown\n";
    md += `- Vulnerability Risk: ${currentReportData.risk.components.vulnerability_risk} / 70\n`;
    md += `- Personnel Risk: ${currentReportData.risk.components.personnel_risk} / 30\n`;
    md += `- Control Gaps: ${currentReportData.risk.components.control_gap} pts\n\n`;
    
    md += "### Detailed Analysis\n\n";
    // Remove HTML tags for cleaner markdown
    let cleanText = currentReportData.risk.detailed_analysis.replace(/<[^>]*>?/gm, '');
    md += cleanText + "\n\n";
    
    md += "## Recommendations\n\n";
    currentReportData.recommendations.forEach(rec => {
        md += `- **[${rec.priority}]** ${rec.text}\n`;
    });
    
    const blob = new Blob([md], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'Security_Risk_Assessment_Report.md';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
});

function resetApp() {
    document.getElementById('chat-history').innerHTML = '';
    document.getElementById('chat-container').classList.add('hidden');
    document.getElementById('results').classList.add('hidden');
    document.getElementById('setup-form').classList.remove('hidden');
    document.getElementById('company-name').value = '';
    document.getElementById('industry').value = '';
    document.getElementById('user-role').value = '';
    document.getElementById('chat-input').disabled = false;
    document.getElementById('send-btn').disabled = false;
    chatSessionState = {};
    currentReportData = null;
}
