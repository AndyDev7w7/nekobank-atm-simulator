# Manual Test Plan - NekoBank ATM

Antes de empezar:

```bash
pip install -r requirements.txt
python run.py
```

Abrir:

```txt
http://127.0.0.1:8000
```

## 1. Login correcto

1. Ingresar cuenta `100001`.
2. Ingresar PIN `1234`.
3. Confirmar que aparece el dashboard de Aiden Dor.

Resultado esperado: login exitoso, saldo visible y estado `Activa`.

## 2. Login incorrecto

1. Cerrar sesion.
2. Ingresar cuenta `100003`.
3. Ingresar PIN incorrecto.

Resultado esperado: mensaje humano de PIN incorrecto e intentos restantes.

## 3. Bloqueo tras 3 intentos fallidos

1. Usar cuenta `100003`.
2. Ingresar PIN incorrecto tres veces.
3. Intentar entrar con PIN correcto `3333`.

Resultado esperado: la cuenta queda bloqueada y no permite login.

## 4. Consulta de saldo

1. Entrar con `100001 / 1234`.
2. Abrir seccion `Saldo`.
3. Presionar `Actualizar saldo`.

Resultado esperado: se muestra el saldo actual sin error.

## 5. Deposito valido

1. Abrir `Depositar`.
2. Enviar monto `100000`.

Resultado esperado: saldo aumenta, se registra historial y aparece recibo.

## 6. Deposito invalido con monto negativo

1. Abrir `Depositar`.
2. Enviar monto `-1`.

Resultado esperado: error claro, no cambia saldo ni historial.

## 7. Deposito invalido con monto cero

1. Abrir `Depositar`.
2. Enviar monto `0`.

Resultado esperado: error claro, no cambia saldo ni historial.

## 8. Retiro valido

1. Abrir `Retirar`.
2. Enviar monto `50000`.

Resultado esperado: saldo baja, historial se actualiza y existe recibo.

## 9. Retiro con saldo insuficiente

1. Abrir `Retirar`.
2. Enviar un monto mayor al saldo disponible.

Resultado esperado: error de fondos insuficientes, no cambia saldo.

## 10. Transferencia valida

1. Abrir `Transferir`.
2. Destino: `100002`.
3. Monto: `75000`.

Resultado esperado: saldo origen baja, cuenta destino sube, historial y recibo se generan.

## 11. Transferencia a cuenta inexistente

1. Abrir `Transferir`.
2. Destino: `999999`.
3. Monto: `1000`.

Resultado esperado: error de cuenta destino inexistente.

## 12. Transferencia a la misma cuenta

1. Abrir `Transferir`.
2. Destino: `100001`.
3. Monto: `1000`.

Resultado esperado: error indicando que no puede transferirse a si mismo.

## 13. Historial actualizado

1. Abrir `Historial`.
2. Revisar movimientos recientes.

Resultado esperado: aparecen tipo, monto, saldo anterior, saldo nuevo, fecha y boton de recibo.

## 14. Recibo generado

1. En historial, presionar `Ver` sobre una transaccion.
2. Revisar el panel `Recibo`.

Resultado esperado: muestra ID, tipo, origen, destino si aplica, monto, saldos, fecha y mensaje.

## 15. Persistencia tras reiniciar backend

1. Realizar una operacion.
2. Detener servidor con `CTRL+C`.
3. Ejecutar otra vez `python run.py`.
4. Entrar con la misma cuenta.

Resultado esperado: saldo e historial siguen presentes.

## 16. Persistencia tras reiniciar la PC

1. Realizar una operacion.
2. Apagar o reiniciar la PC.
3. Volver al proyecto.
4. Ejecutar `python run.py`.
5. Entrar con la misma cuenta.

Resultado esperado: saldo e historial siguen presentes porque SQLite vive en archivo.

## Flujo final sugerido

1. Abrir la app.
2. Login con cuenta `100001` y PIN `1234`.
3. Ver saldo.
4. Depositar `100000`.
5. Retirar `50000`.
6. Transferir `75000` a `100002`.
7. Ver historial.
8. Abrir recibo de la ultima operacion.
9. Cerrar sesion.
10. Intentar login incorrecto 3 veces con otra cuenta.
11. Confirmar bloqueo.
12. Reiniciar servidor.
13. Confirmar que saldos e historial siguen.
