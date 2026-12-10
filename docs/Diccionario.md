# Diccionario de datos
- mercado: id_observacion único, empresa, producto, capacidad y unidad (g/ml sin conversión), precio_publicado_mxn, tipo_precio, piezas_presentacion, iva, envio, fecha_consulta, url, nota, precio_max_mxn, minimo_compra_piezas, precio_unitario_preliminar_mxn, estado_auditoria, comparacion_estricta_validada, revision_fuente. Los campos de auditoría son instantánea histórica, deben revisarse al editar datos. No hay comparaciones estrictas validadas inicialmente.
- catalogo: sku único, producto, precio_iva_mxn por pieza, piezas_por_paquete, costo_variable_sin_iva, stock_actual, origen. No usar precio con IVA en modelos de margen sin normalizar.
- competidores: empresa única, url de referencia, segmento, nota.
- branding: empresa, seis criterios en escala 0–100, evidencia, fecha. Vacío desconocido.
- campanas: fecha, canal, campana, gasto, ingreso_neto, clientes_nuevos, pedidos, sesiones, contribucion_antes_publicidad. MXN sin IVA, misma ventana de atribución.
- tendencias: fecha, serie, valor, fuente. No mezclar escalas diferentes.
- clientes: id_cliente seudónimo, segmento, fecha, compras, ingreso_neto; registros descriptivos.
- foda: tipo, observacion, evidencia.
Los vacíos no son ceros. Identificadores y fechas deben conservarse; no se consultan automáticamente URLs.
