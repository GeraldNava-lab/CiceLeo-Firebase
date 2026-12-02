document.addEventListener('DOMContentLoaded', () => {
    const contenedor = document.getElementById('contenedor-js-carrito');

    // --- 1. LÓGICA PARA LA TIENDA (Guardar productos) ---
    const botonesCarrito = document.querySelectorAll('.btn-carrito');
    
    botonesCarrito.forEach(boton => {
        boton.addEventListener('click', () => {
            const nombre = boton.getAttribute('data-nombre') || "Producto";
            // Buscamos la imagen dentro de la tarjeta para guardarla también
            const tarjeta = boton.closest('.tarjeta-producto');
            const imagen = tarjeta ? tarjeta.querySelector('img').src : '';

            // Obtenemos el carrito actual de la memoria (LocalStorage)
            let carrito = JSON.parse(localStorage.getItem('miCarrito')) || [];
            
            // Agregamos el nuevo producto a la lista
            carrito.push({ nombre: nombre, imagen: imagen });
            
            // Guardamos la lista actualizada en el navegador
            localStorage.setItem('miCarrito', JSON.stringify(carrito));
            
            alert(`✅ ¡"${nombre}" agregado al carrito!`);
        });
    });

    // --- 2. LÓGICA PARA EL CARRITO (Mostrar productos) ---
    if (contenedor) {
        renderizarCarrito();
    }
});

// Función para dibujar los productos en la página de carrito
function renderizarCarrito() {
    const contenedor = document.getElementById('contenedor-js-carrito');
    let carrito = JSON.parse(localStorage.getItem('miCarrito')) || [];

    if (carrito.length === 0) {
        contenedor.innerHTML = `
            <div style="text-align:center; padding:20px;">
                <p>Tu carrito está vacío.</p>
                <a href="/tienda" class="btn-escuchar" style="text-decoration:none; display:inline-block; margin-top:10px;">Volver a la tienda</a>
            </div>
        `;
        return;
    }

    let html = '<div class="lista-carrito" style="background:white; padding:15px; border-radius:15px; box-shadow: 0 2px 5px rgba(0,0,0,0.1);">';
    
    carrito.forEach((prod, index) => {
        html += `
            <div style="display:flex; align-items:center; justify-content:space-between; border-bottom:1px solid #eee; padding:10px 0;">
                <img src="${prod.imagen}" width="50" height="50" style="border-radius:5px; object-fit:cover;">
                <h4 style="flex-grow:1; margin-left:15px; font-size:1rem;">${prod.nombre}</h4>
                <button onclick="eliminarDelCarrito(${index})" style="background:none; border:none; cursor:pointer; font-size:1.2rem;">❌</button>
            </div>
        `;
    });

    html += `
        <div style="margin-top:20px;">
            <button class="btn-hablar" style="width:100%; padding:12px; background:#28a745; color:white; border:none; border-radius:8px; cursor:pointer; font-weight:bold;">
                Confirmar Canje
            </button>
        </div>
    </div>`;
    
    contenedor.innerHTML = html;
}

// Función para borrar un producto específico
function eliminarDelCarrito(index) {
    let carrito = JSON.parse(localStorage.getItem('miCarrito'));
    carrito.splice(index, 1); // Quita el elemento
    localStorage.setItem('miCarrito', JSON.stringify(carrito)); // Guarda el cambio
    renderizarCarrito(); // Vuelve a dibujar la lista
}

