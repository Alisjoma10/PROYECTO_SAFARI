from rest_framework import serializers
from ventas.validaciones import Entero


class ItemSerializer(serializers.Serializer):
    producto_id = Entero(min_value=1)
    cantidad = Entero(min_value=1, max_value=100)
    precio = Entero(min_value=0, max_value=2147483647, required=False)
    observaciones = serializers.CharField(max_length=255, allow_blank=True, default='')
    autorizacion_precio = serializers.CharField(max_length=2048, required=False)
    confirmacion_tarifa = serializers.BooleanField(required=False, default=False)


class PagoSerializer(serializers.Serializer):
    medio = serializers.ChoiceField(choices=['EFECTIVO', 'DEBITO', 'CREDITO', 'TRANSFERENCIA'])
    monto = Entero(min_value=0, max_value=2147483647)
    recibido = Entero(min_value=0, max_value=2147483647, required=False)
    autorizacion = serializers.CharField(max_length=50, allow_blank=True, default='')

    def validate(self, datos):
        if datos['medio'] == 'EFECTIVO' and 'recibido' not in datos:
            raise serializers.ValidationError('Indica el efectivo recibido.')
        return datos


class VentaSerializer(serializers.Serializer):
    codigo = serializers.UUIDField()
    punto_id = Entero(min_value=1)
    items = ItemSerializer(many=True, required=False, default=list)
    pagos = PagoSerializer(many=True, required=False, default=list)
    pedido_id = Entero(min_value=1, required=False)
    pedidos_ids = serializers.ListField(child=Entero(min_value=1), allow_empty=False, required=False)
    atencion_id = Entero(min_value=1, required=False)
    trabajador_id = Entero(min_value=1, required=False)
    modalidad = serializers.ChoiceField(choices=['NORMAL', 'INTERNO_INMEDIATO', 'INTERNO_MENSUAL'], default='NORMAL')
    consumo = serializers.ChoiceField(choices=['PARA_SERVIR', 'PARA_LLEVAR'], default='PARA_LLEVAR')
    mesa_id = Entero(min_value=1, required=False)


class AutorizacionPrecioSerializer(serializers.Serializer):
    codigo = serializers.UUIDField()
    punto_id = Entero(min_value=1)
    producto_id = Entero(min_value=1)
    cantidad = Entero(min_value=1, max_value=100)
    precio = Entero(min_value=0, max_value=2147483647)
    correo = serializers.EmailField()
    clave = serializers.CharField(trim_whitespace=False, write_only=True)
