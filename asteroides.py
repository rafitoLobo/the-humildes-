# asteroides.py
from flask import Blueprint, render_template_string

bp = Blueprint('asteroides', __name__, url_prefix='/asteroides')

PAGE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Conociendo Meteoritos</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body {
            background: #001f3f;
            min-height: 100vh;
            padding: 40px 0;
        }
        .hero-section {
            text-align: center;
            color: white;
            padding: 40px 0;
        }
        .hero-section h1 {
            font-size: 3.5rem;
            font-weight: bold;
            margin-bottom: 20px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.5);
            color: #FFD700;
        }
        .hero-section h1 span {
            display: inline-block;
            opacity: 0;
            animation: fadeInUp 0.6s ease forwards;
        }
        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translateY(30px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        .hero-section p {
            font-size: 1.2rem;
            margin-bottom: 30px;
            opacity: 0;
            animation: fadeIn 1s ease 0.8s forwards;
        }
        @keyframes fadeIn {
            to {
                opacity: 1;
            }
        }
        .carousel-container {
            max-width: 1000px;
            margin: 40px auto;
        }
        .carousel-item img {
            height: 550px;
            object-fit: cover;
            border-radius: 15px;
        }
        .carousel {
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.5);
            border-radius: 15px;
            overflow: hidden;
        }
        .carousel-caption {
            background: rgba(0, 0, 0, 0.8);
            border-radius: 10px;
            padding: 20px;
            bottom: 30px;
        }
        .carousel-caption h5 {
            font-size: 1.8rem;
            font-weight: bold;
            color: #FFD700;
        }
        .carousel-caption h5 span {
            display: inline-block;
            opacity: 0;
            animation: bounceIn 0.5s ease forwards;
        }
        @keyframes bounceIn {
            0% {
                opacity: 0;
                transform: scale(0.3);
            }
            50% {
                transform: scale(1.05);
            }
            100% {
                opacity: 1;
                transform: scale(1);
            }
        }
        .info-cards {
            margin-top: 50px;
        }
        .info-card {
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            border-radius: 15px;
            padding: 30px;
            color: white;
            margin-bottom: 20px;
            border: 1px solid rgba(255, 255, 255, 0.2);
            transition: transform 0.3s ease;
            opacity: 0;
            animation: slideIn 0.8s ease forwards;
        }
        @keyframes slideIn {
            from {
                opacity: 0;
                transform: translateX(-50px);
            }
            to {
                opacity: 1;
                transform: translateX(0);
            }
        }
        .info-card:nth-child(1) { animation-delay: 0.2s; }
        .info-card:nth-child(2) { animation-delay: 0.4s; }
        .info-card:nth-child(3) { animation-delay: 0.6s; }
        .info-card:hover {
            transform: translateY(-5px);
            background: rgba(255, 255, 255, 0.15);
        }
        .info-card h3 {
            font-size: 1.5rem;
            margin-bottom: 15px;
            color: #FFD700;
        }
        .info-card h3 span {
            display: inline-block;
            opacity: 0;
            animation: popIn 0.4s ease forwards;
        }
        @keyframes popIn {
            0% {
                opacity: 0;
                transform: scale(0);
            }
            100% {
                opacity: 1;
                transform: scale(1);
            }
        }
        .btn-back {
            background: rgba(255, 255, 255, 0.2);
            color: white;
            border: 2px solid white;
            padding: 12px 30px;
            border-radius: 25px;
            font-weight: bold;
            transition: all 0.3s ease;
        }
        .btn-back:hover {
            background: white;
            color: #302b63;
        }
        .stats-section {
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            border-radius: 15px;
            padding: 30px;
            margin: 40px 0;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }
        .stat-item {
            text-align: center;
            color: white;
        }
        .stat-item h4 {
            font-size: 2.5rem;
            font-weight: bold;
            margin-bottom: 10px;
            color: #FFD700;
        }
        .stat-item h4 span {
            display: inline-block;
            opacity: 0;
            animation: numberPop 0.6s ease forwards;
        }
        @keyframes numberPop {
            0% {
                opacity: 0;
                transform: scale(0) rotate(-180deg);
            }
            100% {
                opacity: 1;
                transform: scale(1) rotate(0deg);
            }
        }
        .stat-item p {
            font-size: 1rem;
            opacity: 0.9;
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- Hero Section -->
        <div class="hero-section">
            <h1 id="main-title">Conociendo Meteoritos</h1>
            <p>Explora el fascinante mundo de los meteoritos y asteroides</p>
        </div>

        <!-- Carousel de Imágenes -->
        <div class="carousel-container">
            <div id="carouselExampleAutoplaying" class="carousel slide" data-bs-ride="carousel">
                <div class="carousel-indicators">
                    <button type="button" data-bs-target="#carouselExampleAutoplaying" data-bs-slide-to="0" class="active" aria-current="true" aria-label="Slide 1"></button>
                    <button type="button" data-bs-target="#carouselExampleAutoplaying" data-bs-slide-to="1" aria-label="Slide 2"></button>
                    <button type="button" data-bs-target="#carouselExampleAutoplaying" data-bs-slide-to="2" aria-label="Slide 3"></button>
                    <button type="button" data-bs-target="#carouselExampleAutoplaying" data-bs-slide-to="3" aria-label="Slide 4"></button>
                    <button type="button" data-bs-target="#carouselExampleAutoplaying" data-bs-slide-to="4" aria-label="Slide 5"></button>
                </div>
                <div class="carousel-inner">
                    <div class="carousel-item active">
                        <img src="https://images.unsplash.com/photo-1446776653964-20c1d3a81b06?w=1200" class="d-block w-100" alt="Nebulosa espacial">
                        <div class="carousel-caption d-none d-md-block">
                            <h5 class="carousel-title">Nebulosa Cósmica</h5>
                            <p>Maravillas del universo profundo donde nacen las estrellas</p>
                        </div>
                    </div>
                    <div class="carousel-item">
                        <img src="https://images.unsplash.com/photo-1462331940025-496dfbfc7564?w=1200" class="d-block w-100" alt="Galaxia espiral">
                        <div class="carousel-caption d-none d-md-block">
                            <h5 class="carousel-title">Galaxia Espiral</h5>
                            <p>Millones de estrellas girando en una danza cósmica eterna</p>
                        </div>
                    </div>
                    <div class="carousel-item">
                        <img src="https://images.unsplash.com/photo-1419242902214-272b3f66ee7a?w=1200" class="d-block w-100" alt="Vía Láctea">
                        <div class="carousel-caption d-none d-md-block">
                            <h5 class="carousel-title">Vía Láctea</h5>
                            <p>Nuestro hogar galáctico con billones de mundos por descubrir</p>
                        </div>
                    </div>
                    <div class="carousel-item">
                        <img src="https://images.unsplash.com/photo-1464802686167-b939a6910659?w=1200" class="d-block w-100" alt="Constelaciones">
                        <div class="carousel-caption d-none d-md-block">
                            <h5 class="carousel-title">Cielo Estrellado</h5>
                            <p>Constelaciones que han guiado a la humanidad por milenios</p>
                        </div>
                    </div>
                    <div class="carousel-item">
                        <img src="https://images.unsplash.com/photo-1558470598-a5dda9640f68?w=1200" class="d-block w-100" alt="Planeta">
                        <div class="carousel-caption d-none d-md-block">
                            <h5 class="carousel-title">Planetas Lejanos</h5>
                            <p>Mundos distantes esperando ser explorados</p>
                        </div>
                    </div>
                </div>
                <button class="carousel-control-prev" type="button" data-bs-target="#carouselExampleAutoplaying" data-bs-slide="prev">
                    <span class="carousel-control-prev-icon" aria-hidden="true"></span>
                    <span class="visually-hidden">Anterior</span>
                </button>
                <button class="carousel-control-next" type="button" data-bs-target="#carouselExampleAutoplaying" data-bs-slide="next">
                    <span class="carousel-control-next-icon" aria-hidden="true"></span>
                    <span class="visually-hidden">Siguiente</span>
                </button>
            </div>
        </div>

        <!-- Estadísticas -->
        <div class="stats-section">
            <div class="row">
                <div class="col-md-4">
                    <div class="stat-item">
                        <h4 class="stat-number">30,000+</h4>
                        <p>Asteroides Cercanos a la Tierra</p>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="stat-item">
                        <h4 class="stat-number">1,000+</h4>
                        <p>Meteoritos Catalogados</p>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="stat-item">
                        <h4 class="stat-number">24/7</h4>
                        <p>Monitoreo NASA Activo</p>
                    </div>
                </div>
            </div>
        </div>

        <!-- Tarjetas Informativas -->
        <div class="info-cards">
            <div class="row">
                <div class="col-md-4">
                    <div class="info-card">
                        <h3 class="card-title">¿Qué son los Meteoritos?</h3>
                        <p>Los meteoritos son fragmentos de asteroides o cometas que sobreviven al viaje a través de la atmósfera y llegan a la superficie terrestre.</p>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="info-card">
                        <h3 class="card-title">Asteroides vs Meteoritos</h3>
                        <p>Los asteroides son rocas espaciales que orbitan el Sol. Cuando un fragmento entra en la atmósfera, se convierte en meteoro, y si llega al suelo, es un meteorito.</p>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="info-card">
                        <h3 class="card-title">Datos de la NASA</h3>
                        <p>La NASA monitorea constantemente miles de objetos cercanos a la Tierra para proteger nuestro planeta de posibles impactos.</p>
                    </div>
                </div>
            </div>
        </div>

        <!-- Información adicional -->
        <div class="info-cards mt-4">
            <div class="info-card">
                <h3 class="card-title">Sistema de Monitoreo NEO</h3>
                <p>El Near-Earth Object (NEO) program de la NASA cataloga y monitorea asteroides y cometas que pasan cerca de la Tierra. Actualmente hay más de 30,000 objetos cercanos a la Tierra identificados, y se descubren aproximadamente 3,000 nuevos cada año.</p>
                <p class="mt-3"><strong>Funciones principales:</strong></p>
                <ul>
                    <li>Detección temprana de objetos potencialmente peligrosos</li>
                    <li>Cálculo de trayectorias orbitales precisas</li>
                    <li>Evaluación de riesgos de impacto</li>
                    <li>Coordinación internacional para defensa planetaria</li>
                </ul>
            </div>
        </div>
    </div>
    <div class="hero-section">
            <a href="/" class="btn btn-back">← Volver al Inicio</a>
        </div>
    
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        // Animar título principal letra por letra
        function animateText(element, text) {
            element.innerHTML = '';
            text.split('').forEach((char, i) => {
                const span = document.createElement('span');
                span.textContent = char === ' ' ? '\u00A0' : char;
                span.style.animationDelay = `${i * 0.05}s`;
                element.appendChild(span);
            });
        }

        // Animar títulos del carrusel
        function animateCarouselTitle(element) {
            const text = element.textContent;
            element.innerHTML = '';
            text.split('').forEach((char, i) => {
                const span = document.createElement('span');
                span.textContent = char === ' ' ? '\u00A0' : char;
                span.style.animationDelay = `${i * 0.03}s`;
                element.appendChild(span);
            });
        }

        // Animar números de estadísticas
        function animateStatNumbers() {
            document.querySelectorAll('.stat-number').forEach((stat, index) => {
                const text = stat.textContent;
                stat.innerHTML = '';
                text.split('').forEach((char, i) => {
                    const span = document.createElement('span');
                    span.textContent = char === ' ' ? '\u00A0' : char;
                    span.style.animationDelay = `${(index * 0.3) + (i * 0.05)}s`;
                    stat.appendChild(span);
                });
            });
        }

        // Animar títulos de tarjetas
        function animateCardTitles() {
            document.querySelectorAll('.card-title').forEach((title, index) => {
                const text = title.textContent;
                title.innerHTML = '';
                text.split('').forEach((char, i) => {
                    const span = document.createElement('span');
                    span.textContent = char === ' ' ? '\u00A0' : char;
                    span.style.animationDelay = `${(index * 0.2) + (i * 0.03)}s`;
                    title.appendChild(span);
                });
            });
        }

        // Ejecutar animaciones al cargar
        window.addEventListener('DOMContentLoaded', function() {
            const mainTitle = document.getElementById('main-title');
            animateText(mainTitle, mainTitle.textContent);
            animateStatNumbers();
            animateCardTitles();
            
            // Animar título del carrusel cuando cambie de slide
            const carousel = document.getElementById('carouselExampleAutoplaying');
            carousel.addEventListener('slid.bs.carousel', function () {
                const activeTitle = carousel.querySelector('.carousel-item.active .carousel-title');
                if (activeTitle) {
                    animateCarouselTitle(activeTitle);
                }
            });
            
            // Animar el primer título del carrusel
            const firstTitle = carousel.querySelector('.carousel-item.active .carousel-title');
            if (firstTitle) {
                animateCarouselTitle(firstTitle);
            }
        });
    </script>
</body>
</html>
"""

@bp.route('/')
def index_asteroides():
    return render_template_string(PAGE)