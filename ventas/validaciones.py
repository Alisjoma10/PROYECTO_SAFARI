from rest_framework import serializers


class Entero(serializers.IntegerField):
    # Los montos llegan como números enteros JSON, no como texto ni decimales.
    def to_internal_value(self, data):
        if type(data) is not int:
            self.fail('invalid')
        return super().to_internal_value(data)
