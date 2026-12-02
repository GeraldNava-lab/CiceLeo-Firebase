// --- FUNCIÓN PRINCIPAL DE VOZ ---
function asistenteDice(texto) {
    window.speechSynthesis.cancel();
    const speech = new SpeechSynthesisUtterance(texto);
    speech.lang = 'es-MX';
    speech.rate = 0.9;
    window.speechSynthesis.speak(speech);
}

// --- ACTIVAR AUDIO CON EL PRIMER TOQUE ---
let audioActivado = false;

document.addEventListener("click", () => {
    if (!audioActivado) {
        audioActivado = true;
        const pagina = document.body.dataset.pagina;

        if (pagina === "registro") {
            // Saludo general para la pantalla de entrada
            asistenteDice("Bienvenido a CiceLeo. No te preocupes si no sabes leer. Para entrar rápido, busca el botón blanco con el logo de colores de Google y dale un toque. Si quieres crear una cuenta nueva, toca los cuadros blancos.");
        }
    }
}, { once: true });

// --- VOZ PARA LOS BOTONES QUE CAMBIAN DE FORMULARIO ---
const btnIrARegistro = document.getElementById("btn__registrarse");
const btnIrALogin = document.getElementById("btn__iniciar-sesion");

if (btnIrARegistro) {
    btnIrARegistro.addEventListener("click", () => {
        asistenteDice("Cambiamos a Crear Cuenta. Toca los cuadros blancos para que te diga qué escribir.");
    });
}

if (btnIrALogin) {
    btnIrALogin.addEventListener("click", () => {
        asistenteDice("Cambiamos a Iniciar Sesión. Puedes usar tu correo o el botón de Google.");
    });
}

// --- LÓGICA DE AYUDA EN CAMPOS (PARA REGISTRO Y LOGIN) ---
window.addEventListener("load", () => {
    // Definimos qué decir para cada campo por su nombre
    const mensajesCampos = {
        "nombre_completo": "Escribe tu nombre y tus apellidos aquí.",
        "correo": "Escribe tu correo electrónico aquí.",
        "usuario": "Escribe un nombre de usuario o apodo aquí.",
        "contraseña": "Crea una contraseña que puedas recordar."
    };

    // Buscamos todos los inputs y les ponemos el evento de voz
    Object.keys(mensajesCampos).forEach(nombre => {
        const campos = document.getElementsByName(nombre);
        
        // Como puede haber varios (uno en login y otro en registro), recorremos todos
        campos.forEach(campo => {
            campo.addEventListener("focus", () => {
                asistenteDice(mensajesCampos[nombre]);
            });
        });
    });
});

