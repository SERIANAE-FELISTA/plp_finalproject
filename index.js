const chatWindow = document.getElementById('chat-window');
const userInput = document.getElementById('user-input');
const sendBtn = document.getElementById('send-btn');
const incomeInput = document.getElementById('income');

const backendURL = "http://127.0.0.1:8000/chat";

function appendMessage(text, className) {
    const msgDiv = document.createElement('div');
    msgDiv.className = 'message ' + className;
    msgDiv.innerText = text;
    chatWindow.appendChild(msgDiv);
    chatWindow.scrollTop = chatWindow.scrollHeight;
}

async function sendMessage() {
    const message = userInput.value.trim();
    const income = parseFloat(incomeInput.value) || null;

    if (!message) return;

    appendMessage(message, 'user-msg');
    userInput.value = '';

    try {
        const response = await fetch(backendURL, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({message, income})
        });

        if (!response.ok) throw new Error("Server error");

        const data = await response.json();
        let botReply = data.reply;

        // Display plan or recommendation if exists
        if (data.suggestion?.plan) {
            const plan = data.suggestion.plan;
            botReply += `\nSavings Plan: ${plan.monthly_required} per month for ${plan.timeline_months} months.`;
        }
        if (data.suggestion?.recommendation) {
            const rec = data.suggestion.recommendation;
            botReply += `\nRecommendation: ${rec.recommended_type}. ${rec.rationale}`;
        }

        appendMessage(botReply, 'bot-msg');
    } catch (err) {
        appendMessage("Error: Could not reach server.", 'bot-msg');
    }
}

sendBtn.addEventListener('click', sendMessage);
userInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') sendMessage();
});
