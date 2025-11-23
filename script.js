async function sendMessage() {
    const message = document.getElementById("message").value;
    if (!message) return;

    try {
        const res = await fetch("http://127.0.0.1:8000/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message })
        });

        const data = await res.json();
        document.getElementById("chat").innerHTML += `<p><b>You:</b> ${message}</p>`;
        document.getElementById("chat").innerHTML += `<p><b>Bot:</b> ${data.reply}</p>`;
    } catch (err) {
        alert("Could not reach server. Make sure backend is running.");
    }

    document.getElementById("message").value = "";
}
