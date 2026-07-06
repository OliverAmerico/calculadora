# 📊 Calculadora de Simulación en Python

## Autor

**Oliver Calcinas**

Carrera: Ingeniería de Sistemas

Materia: Simulación de Sistemas

---

# Descripción

La Calculadora de Simulación es una aplicación desarrollada en Python con interfaz gráfica que permite generar números pseudoaleatorios y aplicar las principales pruebas estadísticas de uniformidad vistas durante la materia.

El proyecto fue desarrollado con fines académicos para facilitar la comprensión de los métodos de simulación mediante una interfaz intuitiva y resultados gráficos.

---

# Funcionalidades

## Generadores de números pseudoaleatorios

- Cuadrados Medios
- Productos Medios
- Congruencial Lineal

## Pruebas estadísticas

- Prueba de Promedio
- Prueba de Varianza
- Prueba Chi-Cuadrada
- Prueba Kolmogorov-Smirnov

## Simulación

- Método Monte Carlo
- Casino - Ruleta

---

# Tecnologías utilizadas

- Python 3
- PyQt6
- NumPy
- Matplotlib

---

# Instalación

## 1. Clonar el repositorio

```bash
git clone https://github.com/OliverAmerico/calculadora.git
```

## 2. Entrar a la carpeta

```bash
cd calculadora
```

## 3. Instalar dependencias

```bash
pip install pyqt6 numpy matplotlib
```

## 4. Ejecutar

```bash
python main.py
```

---

# Estructura del proyecto

```
Calculadora/
│
├── main.py
├── README.md
├── requirements.txt
│
├── assets/
│
├── ui/
│
├── pruebas/
│
└── simulacion/
```

---

# Descripción de módulos

## Cuadrados Medios

Genera números pseudoaleatorios utilizando el método de cuadrados medios.

---

## Productos Medios

Genera números pseudoaleatorios utilizando productos entre semillas consecutivas.

---

## Congruencial Lineal

Genera números pseudoaleatorios mediante la fórmula:

X(n+1)= (aXn+c) mod m

---

## Prueba de Promedio

Evalúa si el promedio de los números generados es cercano al valor esperado de una distribución uniforme.

---

## Prueba de Varianza

Comprueba si la varianza cumple los criterios establecidos para una distribución uniforme.

---

## Prueba Chi-Cuadrada

Compara las frecuencias observadas con las frecuencias esperadas para verificar la uniformidad.

---

## Prueba Kolmogorov-Smirnov

Analiza la máxima diferencia entre la distribución empírica y la distribución teórica uniforme.

---

## Monte Carlo

Realiza simulaciones mediante generación de puntos aleatorios para estimar valores como π.

---

## Casino - Ruleta

Simula apuestas en una ruleta europea permitiendo apostar a:

- Rojo
- Negro
- Par
- Impar
- 1-18
- 19-36
- Número específico

---

# Capturas del sistema

## Menú Principal

📷 Insertar captura del menú principal.

## Cuadrados Medios

📷 Insertar captura.

## Productos Medios

📷 Insertar captura.

## Congruencial Lineal

📷 Insertar captura.

## Prueba Chi-Cuadrada

📷 Insertar captura.

## Kolmogorov

📷 Insertar captura.

## Monte Carlo

📷 Insertar captura.

## Casino

📷 Insertar captura.

---

# Conclusiones

La calculadora permite aplicar los principales métodos de simulación estudiados durante la materia mediante una interfaz gráfica amigable, facilitando el análisis de números pseudoaleatorios y la interpretación de los resultados obtenidos.

---

# Licencia

Proyecto académico desarrollado para la materia de Simulación de Sistemas.

Autor: Oliver Calcinas