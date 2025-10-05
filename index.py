from flask import Flask, render_template_string, url_for, redirect
from asteroides import bp as asteroides_bp
import os

app = Flask(__name__)
app.register_blueprint(asteroides_bp)

# URL donde corre tu simulador (Streamlit normalmente)
SIM_URL = os.getenv("SIM_URL", "http://127.0.0.1:8501")


@app.route("/simulador")
def simulador():
    # Redirige al simulador
    return redirect(SIM_URL, code=302)
@app.route("/backend/ui/app")
def backend_ui_app():
    return redirect(SIM_URL, code=302)
# Datos del equipo
TEAM_DATA = [
    {
        'name': 'Michel Alvarez Laura',
        'role': 'Desarrolladora en frontend',
        'image': 'static/equipo/michel.jpeg',
        'description': 'Estudiante de ultimo año en la carrera de informatica, Universidad Mayor de San Andres'
    },
    {
        'name': 'Alessandro Rafael Lobo Quispe',
        'role': 'Desarrollador backend, diseñador grafico y marketing',
        'image': 'static/equipo/lobo.jpeg',
        'description': 'Experto en sistemas de monitoreo espacial y análisis de datos, Estudiante de la carrera de informatica, Universidad Mayor de San Andres'
    },

    {
        'name': 'Jhoel Mamani Chipana',
        'role': 'Desarrollador backend ',
        'image': 'static/equipo/jhoel.jpeg',
        'description': 'estudiante universitario de la carrera de informatica, Universidad Mayor de San Adres.'
    },
    {
        'name': 'Adrian Guillermo Blanco Garfias',
        'role': 'Mentor',
        'image': 'static/equipo/adrian.jpeg',
        'description': 'Estudiante de informatica en los ultimos semestres, con experiencia en desarrollo de sistemas para microempresas.'
    }
]

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Locura de Meteoritos</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #0a0e27;
            color: #fff;
        }
        .hero-title {
           font-size: clamp(2rem, 5vw, 4rem);
           font-weight: 900;
           text-align: center;
           line-height: 1.2;
           color: #FFD700;
        }

        .hero-section {
            position: relative;
            min-height: 400px;
            display: flex;
            align-items: center;
            overflow: hidden;
            background: linear-gradient(135deg, #0047AB 0%, #001F5C 100%);
            margin-bottom: 30px;
            border-radius: 10px;
        }

        .hero-background {
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: 1;
        }

        .hero-background img,
        .hero-background video {
            width: 100%;
            height: 100%;
            object-fit: cover;
            opacity: 0.3;
        }

        .hero-overlay {
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, rgba(0, 3, 8, 0.95) 0%, rgba(0, 4, 8, 0.7) 100%, rgba(0, 0, 0, 0.4) 100%);
            z-index: 2;
        }

        .hero-content {
            position: relative;
            z-index: 3;
            color: white;
            padding: 3rem 2rem;
        }

        .hero-description {
            font-size: clamp(0.9rem, 1.5vw, 1.2rem);
            font-weight: 400;
            line-height: 1.6;
            margin-bottom: 2rem;
            max-width: 600px;
            text-shadow: 0 2px 10px rgba(0, 0, 0, 0.5);
            animation: fadeInUp 1s ease-out 0.2s both;
        }

        .hero-btn {
            background: #FFE600;
            color: #000;
            font-size: 1rem;
            font-weight: 700;
            padding: 0.8rem 2.5rem;
            border: none;
            border-radius: 5px;
            text-transform: uppercase;
            letter-spacing: 1px;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(255, 230, 0, 0.4);
            animation: fadeInUp 1s ease-out 0.4s both;
            cursor: pointer;
            margin: 0.5rem;
        }

        .hero-btn:hover {
            background: #FFF200;
            transform: translateY(-3px);
            box-shadow: 0 8px 25px rgba(255, 230, 0, 0.6);
        }

        .hero-image-container {
            position: relative;
            z-index: 3;
            animation: floatAnimation 6s ease-in-out infinite;
            text-align: center;
        }

        .hero-image-container img {
            max-width: 100%;
            height: auto;
            max-height: 300px;
            filter: drop-shadow(0 20px 40px rgba(0, 0, 0, 0.5));
        }

        .grid-lines {
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: 2;
            opacity: 0.1;
            background-image: 
                repeating-linear-gradient(0deg, transparent, transparent 50px, rgba(255,255,255,0.1) 50px, rgba(255,255,255,0.1) 51px),
                repeating-linear-gradient(90deg, transparent, transparent 50px, rgba(255,255,255,0.1) 50px, rgba(255,255,255,0.1) 51px);
        }

        .hero-gif-container {
            position: relative;
            display: flex;
            justify-content: center;
            align-items: center;
            overflow: hidden;
        }

        .hero-gif {
            width: 150%;
            max-width: 600px;
            height: auto;
            -webkit-mask-image: radial-gradient(circle at center,
                rgba(0, 0, 0, 1) 50%,
                rgba(0, 0, 0, 0.8) 70%,
                rgba(247, 243, 243, 0) 100%
            );
            mask-image: radial-gradient(circle at center,
                rgba(0, 0, 0, 1) 50%,
                rgba(0, 0, 0, 0.22) 70%,
                rgba(248, 246, 246, 0) 100%
            );
            -webkit-mask-repeat: no-repeat;
            mask-repeat: no-repeat;
            -webkit-mask-size: cover;
            mask-size: cover;
            transition: all 0.3s ease-in-out;
        }

        .logo-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 1rem 2rem;
            margin-bottom: 2rem;
        }

        .logo-left, .logo-right {
            max-width: 200px;
            height: auto;
            transition: transform 0.3s ease;
        }

        .logo-left:hover, .logo-right:hover {
            transform: scale(1.05);
        }

        .card {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 15px;
            padding: 2rem;
            margin-top: 2rem;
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

        @keyframes floatAnimation {
            0%, 100% {
                transform: translateY(0px) rotate(0deg);
            }
            50% {
                transform: translateY(-20px) rotate(2deg);
            }
        }

        @media (max-width: 768px) {
            .logo-header {
                padding: 0.5rem 1rem;
            }
            
            .logo-left, .logo-right {
                max-width: 160px;
            }
            
            .hero-section {
                min-height: 300px;
            }
            
            .hero-content {
                padding: 2rem 1rem;
            }
            
            .hero-title {
                font-size: 1.8rem;
            }
            
            .hero-description {
                font-size: 0.95rem;
            }
            
            .hero-btn {
                font-size: 0.9rem;
                padding: 0.7rem 2rem;
            }
            
            .hero-image-container {
                margin-top: 2rem;
            }
            
            .hero-image-container img {
                max-height: 200px;
            }
            
            .hero-gif {
                width: clamp(250px, 80%, 600px);
                height: auto;
                display: block;
                margin: 0 auto;
            }
        }
    </style>
</head>
<body>
    <div class="container py-5">
        <!-- Header con logos -->
        <div class="logo-header">
            <img src="static/logo_izquierda.png" alt="Logo Izquierdo" class="logo-left">
            <h1 class="hero-title"> ¡Bienvenido a Locura de Meteoritos! </h1>
            <img src="static/logo_derecha.png" alt="Logo Derecho" class="logo-right">
        </div>

        <!-- Hero Section -->
        <section class="hero-section">
            <!-- Overlay oscuro -->
            <div class="hero-overlay"></div>

            <!-- Líneas decorativas de cuadrícula -->
            <div class="grid-lines"></div>

            <!-- Contenido principal -->
            <div class="container hero-content">
                <div class="row justify-content-center">
                    <!-- Columna de texto centrada -->
                    <div class="col-lg-8 col-md-10 text-center">
                        <div class="hero-gif-container">
                            <img src="static/meteoro.gif" alt="Meteorito animado" class="hero-gif">
                        </div>

                        <p class="hero-description mx-auto">
                            Herramienta de simulación de impacto de meteoritos, tomando en cuenta los datos aportados por la NASA
                        </p>
                        <button class="hero-btn" onclick="window.location.href='/asteroides'">
                         Conociendo Meteoritos
                        </button>
                        <button class="hero-btn" onclick="window.location.href='/backend/ui/app'">
                        Iniciar Simulación
                        </button>

                    </div>
                </div>
            </div>
        </section>
    </div>

    <!-- FOOTER - QUIÉNES SOMOS -->
    <footer style="background: linear-gradient(180deg, #0a0a0a 0%, #1a1a2e 100%); padding: 60px 20px 30px; color: white; margin-top: 80px;">
        <div class="container" style="max-width: 1200px; margin: 0 auto;">
            
            <!-- Título del Footer -->
            <div style="text-align: center; margin-bottom: 50px;">
                <h2 style="font-size: 2.5rem; font-weight: bold; margin-bottom: 15px; color: #FFE600;">
                    👥 Quiénes Somos
                </h2>
                <div style="width: 100px; height: 3px; background: linear-gradient(90deg, #FFE600, #FFC107); margin: 0 auto;"></div>
            </div>

            <!-- Grid de Equipo -->
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 30px; margin-bottom: 50px;">
                {% for member in team %}
                <div style="text-align: center; padding: 25px; background: rgba(255, 255, 255, 0.05); border-radius: 15px; transition: all 0.3s ease; border: 1px solid rgba(255, 255, 255, 0.1);"
                     onmouseover="this.style.background='rgba(255, 255, 255, 0.1)'; this.style.transform='translateY(-5px)'"
                     onmouseout="this.style.background='rgba(255, 255, 255, 0.05)'; this.style.transform='translateY(0)'">
                    
                    <!-- Imagen -->
                    <div style="margin-bottom: 15px;">
                        <img src="{{ member.image }}" 
                             alt="{{ member.name }}"
                             style="width: 100px; height: 100px; border-radius: 50%; object-fit: cover; border: 3px solid #FFE600; box-shadow: 0 5px 15px rgba(255, 230, 0, 0.3);">
                    </div>
                    
                    <!-- Nombre -->
                    <h4 style="font-size: 1.2rem; font-weight: bold; margin-bottom: 5px; color: #FFE600;">
                        {{ member.name }}
                    </h4>
                    
                    <!-- Rol -->
                    <p style="font-size: 0.9rem; color: #FFC107; margin-bottom: 10px; font-weight: 500;">
                        {{ member.role }}
                    </p>
                    
                    <!-- Descripción -->
                    <p style="font-size: 0.85rem; line-height: 1.5; opacity: 0.8; color: #d1d5db;">
                        {{ member.description }}
                    </p>
                </div>
                {% endfor %}
            </div>

            <!-- Línea divisoria -->
            <div style="border-top: 1px solid rgba(255, 255, 255, 0.1); margin: 40px 0;"></div>

            <!-- Información adicional del footer -->
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 30px; margin-bottom: 30px;">
                
                <!-- Columna 1: Sobre Nosotros -->
                <div>
                    <h5 style="font-size: 1.2rem; font-weight: bold; margin-bottom: 15px; color: #FFE600;">
                        🚀 Sobre Nosotros
                    </h5>
                    <p style="font-size: 0.9rem; line-height: 1.6; opacity: 0.8;">
                        Somos un equipo apasionado por la ciencia, la astronomía y la tecnología. Nuestra misión es acercar el conocimiento sobre los meteoritos y su impacto en la Tierra mediante una experiencia interactiva y visual.

A través de esta aplicación, buscamos que estudiantes, curiosos y amantes del espacio comprendan de forma sencilla cómo los meteoritos influyen en nuestro planeta, fomentando la curiosidad científica y la conciencia sobre los fenómenos cósmicos.
                    </p>
                </div>

                <!-- Columna 2: Enlaces Rápidos -->
                <div>
                    <h5 style="font-size: 1.2rem; font-weight: bold; margin-bottom: 15px; color: #FFE600;">
                        📎 Enlaces Rápidos
                    </h5>
                    <ul style="list-style: none; padding: 0;">
                        <li style="margin-bottom: 8px;">
                            <a href="/" style="color: #d1d5db; text-decoration: none; font-size: 0.9rem; transition: color 0.3s;"
                               onmouseover="this.style.color='#FFE600'" 
                               onmouseout="this.style.color='#d1d5db'">
                                → Inicio
                            </a>
                        </li>
                        <li style="margin-bottom: 8px;">
                            <a href="/asteroides" style="color: #d1d5db; text-decoration: none; font-size: 0.9rem; transition: color 0.3s;"
                               onmouseover="this.style.color='#FFE600'" 
                               onmouseout="this.style.color='#d1d5db'">
                                → Conociendo Meteoritos
                            </a>
                        </li>
                        <li style="margin-bottom: 8px;">
                            <a href="#footer" style="color: #d1d5db; text-decoration: none; font-size: 0.9rem; transition: color 0.3s;"
                               onmouseover="this.style.color='#FFE600'" 
                               onmouseout="this.style.color='#d1d5db'">
                                → Quiénes Somos
                            </a>
                        </li>
                    </ul>
                </div>

                <!-- Columna 3: Contacto -->
                <div>
                    <h5 style="font-size: 1.2rem; font-weight: bold; margin-bottom: 15px; color: #FFE600;">
                        📧 Contacto
                    </h5>
                    <p style="font-size: 0.9rem; line-height: 1.8; opacity: 0.8;">
                        📍 La Paz, Bolivia<br>
                        ✉️ info@locurameteorito.com<br>
                        
                    </p>
                </div>
            </div>

            <!-- Copyright -->
            <div style="text-align: center; padding-top: 20px; border-top: 1px solid rgba(255, 255, 255, 0.1);">
                <p style="font-size: 0.9rem; opacity: 0.6; margin: 0;">
                    © 2025 Locura de Meteoritos. Todos los derechos reservados. 
                    <span style="color: #FFE600;">Datos proporcionados por NASA</span>
                </p>
            </div>
        </div>
    </footer>
        
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        function scrollToStats() {
            document.querySelector('.card').scrollIntoView({ 
                behavior: 'smooth',
                block: 'start'
            });
        }
    </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE, team=TEAM_DATA)

if __name__ == "__main__":
    # ajusta el puerto aquí si quieres otro (por defecto 8000)
    port = int(os.getenv("PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=True, use_reloader=False, threaded=True)