# Manual Test Plan

1. **Login Correcto**: Ingresa con `100001` y `1234`. Verifica acceso.
2. **Login Incorrecto**: Ingresa PIN `0000`. Verifica error.
3. **Bloqueo**: Ingresa PIN incorrecto 3 veces con `100002`. Verifica bloqueo al cuarto intento.
4. **Saldo**: Ve al dashboard, confirma el saldo de `$2,500,000`.
5. **Depósito Válido**: Deposita `$50,000`. Verifica recibo y aumento de saldo.
6. **Depósito Inválido**: Intenta con valor `-10` o `0`. Verifica error de UI/API.
7. **Retiro Válido**: Retira `$10,000`. Verifica recibo.
8. **Retiro Insuficiente**: Intenta retirar más de tu saldo. Verifica error.
9. **Transferencia Válida**: Transfiere `$20,000` a `100003`. Verifica recibo.
10. **Transferencia Inexistente**: Intenta transferir a `999999`. Verifica error.
11. **Historial**: Ve al historial y comprueba las últimas 3 transacciones realizadas.
12. **Persistencia**: Cierra el servidor en la terminal. Vuelve a iniciarlo con `python run.py`. Entra con `100001` y `1234`, tu saldo y transacciones deben seguir allí.
