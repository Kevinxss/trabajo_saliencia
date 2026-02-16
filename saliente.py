import cv2

imagen = cv2.imread('00_test.jpg')
alto = imagen.shape[0]
ancho = imagen.shape[1]

def extraer (imagen):
    alto = imagen.shape[0]
    ancho = imagen.shape[1]

    mapa_I = [[0.0 for _ in range(ancho)]for _ in range (alto)]
    mapa_R = [[0.0 for _ in range(ancho)]for _ in range (alto)]
    mapa_G = [[0.0 for _ in range(ancho)]for _ in range (alto)]
    mapa_B = [[0.0 for _ in range(ancho)]for _ in range (alto)]
    mapa_Y = [[0.0 for _ in range(ancho)]for _ in range (alto)]

    maxi_i = 0.0

    #calculammos la intensidad
    for i in range(alto):
        for j in range(ancho):
            b,g,r = imagen[i, j]

            #normalizamos
            r /= 255.0
            g /= 255.0
            b /= 255.0
            Val_i = (r+g+b)/3.0
            mapa_I[i][j] = Val_i
            if Val_i > maxi_i: maxi_i = Val_i

    #calculamos colores normalizados
    ubral = maxi_i/10.0

    for i in range(alto):
        for j in range(ancho):
            b,g,r = imagen[i,j]
            r /= 255.0 
            g /= 255.0
            b /= 255.0
            Val_i = mapa_I[i][j]
            if Val_i > ubral:
                r_nor = r/Val_i
                g_nor = g/Val_i
                b_nor = b/Val_i
            else:
                r_nor =0.0
                g_nor = 0.0
                b_nor = 0.0

            #obtenemos los colores
            R = max(0.0, r_nor - (g_nor - b_nor)/2.0)
            G = max(0.0, g_nor - (r_nor - b_nor)/2.0)
            B = max(0.0, b_nor - (r_nor - g_nor)/2.0)
            Y = max(0.0, (r_nor + g_nor)/2.0 - abs(r_nor - g_nor)/2.0 - b_nor)

            #guardamos

            mapa_R[i][j] = R
            mapa_G[i][j] = G
            mapa_B[i][j] = B
            mapa_Y[i][j] = Y    
    return mapa_I, mapa_R, mapa_G, mapa_B, mapa_Y
if imagen is not None:
    I, R, G, B, Y = extraer(imagen)
    print("Procesamiento completado.")
    print(f"Dimensiones: {len(I)}x{len(I[0])}")
    print(f"Valor Intensidad pixel (10,10): {I[10][10]}")
    print(f"Valor Rojo pixel (10,10): {R[10][10]}")
else:
    print("Error al cargar la imagen")

def kerner_gausiano():
    kerner =[
        [1,4,6,4,1],
        [4,16,24,16,4],
        [6,24,36,24,6],
        [4,16,24,16,4],
        [1,4,6,4,1]
    ]
    return kerner

def convoluvcion(mapa, kerner):
    alto = len(mapa)
    ancho = len(mapa[0])

    kerner_tam = 5
    media = kerner_tam // 2

    #mapa vacio para el resultado
    mapa_suave = [[0.0 for _ in range(ancho)]for _ in range (alto)]

    #recorremos los pixeles
    for i in range(media, alto- media):
        for j in range(media, ancho-media):

            suma = 0.0

            #recorremos el kerner
            for k in range(kerner_tam):
                for m in range(kerner_tam):
                    x = i + (k-media)
                    y = j + (m - media)
                    
                    peso = kerner[k][m]
                    valor_pixel = mapa[x][y]
                    suma += peso * valor_pixel
            #normalizamos
            mapa_suave[i][j] = suma/256.0
    return mapa_suave

def muestreo(mapa):
    alto = len(mapa)
    ancho = len(mapa[0])

    altoN = alto // 2
    anchoN = ancho//2 

    mapa_reducido= [[0.0 for _ in range(anchoN)]for _ in range(altoN)]

    for i in range(altoN):
        for j in range(anchoN):
            #tomamos pares
            mapa_reducido[i][j] = mapa[i*2][j*2]
    return mapa_reducido

#creamos la piramide con las escalas
def piramide_Gaus(mapa, niveles=9):
    piramide = []

    actual = mapa 
    piramide.append(actual)

    kerner = kerner_gausiano()
    #generamos las escalas
    for n in range(1, niveles):
        suavizado = convoluvcion(actual, kerner)

        reducido = muestreo(suavizado)

        piramide.append(reducido)

        actual = reducido
    return piramide

#Diferencias de centros
def reescalar(imagen, anchobjetivo, altobjetivo):
    alto = len(imagen)
    ancho = len(imagen[0])

    imagenGd = [[0.0 for _ in range(anchobjetivo)]for _ in range(altobjetivo)]

    #calculamos ratios
    r_filas = alto / altobjetivo
    r_columnas = ancho / anchobjetivo

    for i in range(altobjetivo):
        for j in range(anchobjetivo):
            #buscamos el vecino 
            fila_origen = int(i*r_filas)
            columna_origen= int(j*r_columnas)

            #aseguramos el desborde

            fila_origen = min(fila_origen, alto -1)
            columna_origen = min(columna_origen, ancho -1)

            imagenGd[i][j] = imagen[fila_origen][columna_origen]
    return imagenGd

#aplicamos formula de las diferencias

def diferencia_periferia(piramide):
    mapa_caract = []

    centros = [2,3,4]
    deltas = [3,4]

    print(f"calculando mapas")

    for c in centros:
        for d in deltas:

            s = c+d
            #obtenemos los mapas
            mapa_c = piramide[c]
            mapa_s = piramide[s]

            #dimensiones del centro al objeto
            alto_c = len(mapa_c)
            ancho_c = len(mapa_c[0])

            #interpolamos el mapa al tamaño c
            mapa_s_rescalado = reescalar(mapa_s, ancho_c, alto_c)

            #restamos el punto a punto
            mapa_resultado = [[0.0 for _ in range(ancho_c)] for _ in range(alto_c)]

            for i in range(alto_c):
                for j in range(ancho_c):
                    val_c = mapa_c[i][j]
                    val_s = mapa_s_rescalado[i][j]

                    #restamos
                    mapa_resultado[i][j] = abs(val_c - val_s)

            mapa_caract.append(mapa_resultado) 
    return mapa_caract

#buscamos lo maximos locales o los vecinos minimos
def maximos_locales(mapa):
    alto = len(mapa)
    ancho = len(mapa[0])

    maximos=[]
    #evitamos los border
    for i in range(1, alto -1):
        for j in range(1, ancho -1):
            val = mapa[i][j]

            #verificamos si es mayor a los vecinos
            es_pico = True
            if val <= mapa[i-1][j-1] or val <= mapa[i-1][j] or val <= mapa[i-1][j+1]: es_pico = False
            elif val <= mapa[i][j-1] or val <= mapa[i][j+1] : es_pico = False
            elif val <= mapa[i+1][j+1] or val <= mapa[i+1][j] or val <= mapa[i+1][j-1]: es_pico = False

            if es_pico and val > 0.0001:
                maximos.append(val)
    return maximos

def operador_normalizacion(mapa):
    alto = len(mapa)
    ancho = len(mapa[0])

    #normalizamos el rango
    min_val = 99999.0
    max_val = -99999.0

    for fila in mapa:
        for val in fila:
            if val < min_val: min_val = val
            if val > max_val: max_val = val

    rango = max_val - min_val
    if rango == 0: return mapa

    #hacemos el mapa normalizado 
    mapa_norm = [[0.0 for _ in range(ancho)]for _ in range(alto)]
    for i in range(alto):
        for j in range(ancho):
            mapa_norm[i][j] = (mapa[i][j] - min_val) / rango if rango > 0 else 0.0
    
    #encontrar el maximo global
    M = 1.0
    #encontrar los maximos en el proemdio de los locales
    locales = maximos_locales(mapa_norm)

    if len(locales)<= 1:
        m_bar = 0.0
    else:
        suma_locales = sum(locales)

        m_bar = (suma_locales - M )/ (len(locales)-1)
        if m_bar < 0 : m_bar = 0
    #elevamos el mapa al cuadrado

    cuadrado = (M - m_bar)**2 # es el factor de multiplicacion

    mapa_final = [[0.0 for _ in range(ancho)]for _ in range(alto)]

    for i in range(alto):
        for j in range(ancho):
            mapa_final[i][j] = mapa_norm[i][j] * cuadrado
    return mapa_final

#Hay que sacar a escala 4 y sumarlos

def sumar_mapa(lista_mapas, anchobjetivo, altoobjetivo):
    suma = [[0.0 for _ in range(anchobjetivo)] for _ in range(altoobjetivo)]

    for mapa in lista_mapas:
        mapa_redimencionado = reescalar(mapa, anchobjetivo, altoobjetivo)

        for i in range(altoobjetivo):
            for j in range(anchobjetivo):
                suma[i][j] += mapa_redimencionado[i][j]

    return suma

def diferencia_color(piramide_A, piramide_B):
    mapa_caract = []
    centros = [2, 3, 4]
    deltas = [3, 4]
    for c in centros:
        for d in deltas:
            s = c + d
            
          # El Centro (A - B) 
            
            mapa_A_c = piramide_A[c]
            mapa_B_c = piramide_B[c]
            alto = len(mapa_A_c)
            ancho = len(mapa_A_c[0])
            
            # Calculamos A - B 
            term_centro = [[0.0 for _ in range(ancho)] for _ in range(alto)]
            for i in range(alto):
                for j in range(ancho):
                    term_centro[i][j] = mapa_A_c[i][j] - mapa_B_c[i][j]
            
            # La Periferia (B - A) -
            mapa_A_s = piramide_A[s]
            mapa_B_s = piramide_B[s]
            
            # Interpolamos 
            mapa_A_s_grande = reescalar(mapa_A_s, ancho, alto)
            mapa_B_s_grande = reescalar(mapa_B_s, ancho, alto)
            
            # Calculamos B - A
            term_periferia = [[0.0 for _ in range(ancho)] for _ in range(alto)]
            for i in range(alto):
                for j in range(ancho):
                    term_periferia[i][j] = mapa_B_s_grande[i][j] - mapa_A_s_grande[i][j]
            
            #Resta Final Centro - Periferia 
            mapa_resultado = [[0.0 for _ in range(ancho)] for _ in range(alto)]
            for i in range(alto):
                for j in range(ancho):
                    val_centro = term_centro[i][j]
                    val_periferia = term_periferia[i][j]
                    
                    # La fórmula dice restar el término de periferia al de centro
                    # Y tomar valor absoluto
                    diferencia = val_centro - val_periferia
                    mapa_resultado[i][j] = abs(diferencia)
            
            mapa_caract.append(mapa_resultado)
            
    return mapa_caract

#finalmente generamos el ultimo mapa saliente
def mapa_saliente(piramide_I, piramide_R, piramide_G, piramide_B, piramide_Y):
    #intensidad
    map_I = diferencia_periferia(piramide_I)
    #colores
    map_RG = diferencia_color(piramide_R, piramide_G)
    map_BY = diferencia_color(piramide_B, piramide_Y)

    #aplicamos la normalizacion
    mapa_I_normalizado = [operador_normalizacion(m) for m in map_I]
    mapa_RG_normalizado = [operador_normalizacion(m) for m in map_RG]
    mapa_BY_normalizado = [operador_normalizacion(m) for m in map_BY]

    #hacemos mapas de conspicuidad
    ref = piramide_I[4]
    alt4 = len(ref)
    ach4 = len(ref[0])

    print("Creando mapa de conspicuidad en intensidad")
    conspicuidad_I = sumar_mapa(mapa_I_normalizado, ach4, alt4)

    print("Creando mapa de conspicuidad en color")
    conspicuidad_Color = mapa_RG_normalizado + mapa_BY_normalizado
    mapa_cons_color = sumar_mapa(conspicuidad_Color,ach4, alt4)

    #mormalizamos los mapas

    norm_I = operador_normalizacion(conspicuidad_I)
    norm_C = operador_normalizacion(mapa_cons_color)

    saliencia = [[0.0 for _ in range(ach4)]for _ in range(alt4)]

    for i in range(alt4):
        for j in range(ach4):
            saliencia[i][j] =(norm_I[i][j] + norm_C[i][j])/2.0
    return saliencia


#imprimir
if imagen is not None:
    print("1. Extrayendo características...")
    I, R, G, B, Y = extraer(imagen)
    
    print("2. Generando pirámides gaussianas...")
    piramide_I = piramide_Gaus(I)
    piramide_R = piramide_Gaus(R)
    piramide_G = piramide_Gaus(G)
    piramide_B = piramide_Gaus(B)
    piramide_Y = piramide_Gaus(Y)

    print("3. Calculando Saliencia (Competencia Centro-Periferia)...")
    mapa_final = mapa_saliente(piramide_I, piramide_R, piramide_G, piramide_B, piramide_Y)

    print("Proceso completado.")

    # Visualización
    import matplotlib.pyplot as plt
    
    plt.figure(figsize=(10, 5))
    
    plt.subplot(1, 2, 1)
    plt.imshow(cv2.cvtColor(imagen, cv2.COLOR_BGR2RGB))
    plt.title("Imagen Original")
    plt.axis('off')

    plt.subplot(1, 2, 2)
    # 'inferno' o 'hot' ayudan a ver mejor los picos que 'gray'
    plt.imshow(mapa_final, cmap='inferno') 
    plt.title("Mapa de Saliencia Final")
    plt.axis('off')
    
    plt.tight_layout()
    plt.show()

else:
    print("Error: No se pudo cargar la imagen '00_test.jpg'")