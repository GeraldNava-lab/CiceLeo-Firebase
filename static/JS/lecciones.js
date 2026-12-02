// ================= CONFIGURACIÓN GLOBAL =================
let palabraCorrecta = "";
let progresoGuardado = false;

function setPalabra(palabra) {
    palabraCorrecta = palabra.toLowerCase();
    progresoGuardado = false;
    console.log("Palabra actual:", palabraCorrecta);
}


// ================= AUDIO =================
function reproducirAudio() {
    if (!palabraCorrecta) {
        asistenteDice("Selecciona una lección primero");
        return;
    }

    if (typeof asistenteDice === "function") {
        asistenteDice(palabraCorrecta.toUpperCase());
    } else {
        const voz = new SpeechSynthesisUtterance(palabraCorrecta);
        voz.lang = "es-MX";
        window.speechSynthesis.speak(voz);
    }
}


// ================= MICRÓFONO =================
function activarMicrofono() {
    const btn = document.getElementById("btn-micro");
    const feedback = document.getElementById("feedback");
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!Recognition) {
        alert("Tu navegador no soporta reconocimiento de voz. Usa Chrome.");
        return;
    }

    if (!palabraCorrecta) {
        alert("Primero toca una imagen o selecciona una lección.");
        return;
    }

    const recognition = new Recognition();
    recognition.lang = "es-MX";

    recognition.onstart = () => {
        if (btn) {
            btn.classList.add("grabando");
            btn.innerText = "Escuchando...";
        }
        if (feedback) feedback.innerText = "Di la palabra...";
    };

    recognition.onresult = (event) => {
        const voz = event.results[0][0].transcript.toLowerCase().trim();

        if (voz.includes(palabraCorrecta)) {
            if (feedback) {
                feedback.innerHTML = `✅ ¡Correcto! Dijiste ${palabraCorrecta.toUpperCase()}`;
            }

            if (typeof asistenteDice === "function") {
                asistenteDice("¡Muy bien!");
            }

            if (!progresoGuardado) {
                progresoGuardado = true;
                enviarProgreso(palabraCorrecta);
            }

        } else {
            if (feedback) {
                feedback.innerHTML = `❌ Dijiste "${voz}". Intenta: ${palabraCorrecta.toUpperCase()}`;
            }

            asistenteDice("Intenta otra vez");
        }
    };

    recognition.onend = () => {
        if (btn) {
            btn.classList.remove("grabando");
            btn.innerText = "Decir palabra";
        }
    };

    recognition.start();
}


// ================= PROGRESO =================
function enviarProgreso(leccion) {
    fetch('/guardar_progreso', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ leccion: leccion })
    });
}


// ================= BOT =================
function conectarConBot(mensajeUsuario) {
    fetch('/preguntar_bot', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ mensaje: mensajeUsuario })
    })
    .then(res => res.json())
    .then(data => {
        if (data.respuesta && typeof asistenteDice === "function") {
            asistenteDice(data.respuesta);
        }
    });
}


// ================= NAVEGACIÓN =================
let leccionActual = 1;

function siguienteLeccion() {
    leccionActual++;

    if (leccionActual === 2) {
        document.getElementById("leccion2")?.scrollIntoView({ behavior: "smooth" });
        setPalabra("entrada");
        asistenteDice("Lección 2. Letra E con la palabra ENTRADA.");
    }

    if (leccionActual === 3) {
        document.getElementById("leccion3")?.scrollIntoView({ behavior: "smooth" });
        setPalabra("inicio");
        asistenteDice("Lección 3. Letra I con la palabra INICIO.");
    }

    if (leccionActual === 4) {
        document.getElementById("leccion4")?.scrollIntoView({ behavior: "smooth" });
        setPalabra("uno");
        asistenteDice("Lección 4. Letras O y U.");
    }

    if (leccionActual > 4) {
        asistenteDice("¡Felicidades! Terminaste el nivel 1.");
    }
}
function check(p){
    setPalabra(p);
    let r = prompt("¿O o U?");
    if(p.startsWith(r.toLowerCase())){
        asistenteDice("Correcto");
    }else{
        asistenteDice("Incorrecto");
    }
}