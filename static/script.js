async function sendMessage() {
  const input = document.getElementById("userInput");
  const message = input.value;

  const response = await fetch("/chatbot", {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({ mensaje: message })
  });

  const data = await response.json();
  const respuesta = data.respuesta;

  const log = document.getElementById("chatlog");
  log.innerHTML += <p><strong>You:</strong> ${message}</p>;
  log.innerHTML += <p><strong>Bot:</strong> ${respuesta}</p>;

  input.value = "";
}