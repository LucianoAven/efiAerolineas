from django.contrib.auth.models import User
from rest_framework import serializers
from aerolinea.models import (
    Avion, 
    Asiento,
    Boleto,
    Pasajero,
    Reserva,
    Vuelo
)


class UserSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        required=True,
        allow_blank=False,
    )

    class Meta:
        model = User
        fields = [
            'pk', 'username', 'password', 
            'email', 'is_active', 'is_staff'
        ]

    def create(self, validated_data):
        password = validated_data.pop('password', None)
        user = User(**validated_data)
        if password:
            user.set_password(password)
        else:
            user.set_password(User.objects.make_random_password())
            
        user.save()
        
        return user
    
    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()

        return instance


class PasajeroSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Pasajero
        fields = [
            'pk', 'nombre', 'documento', 
            'email', 'telefono', 
            'fecha_nacimiento', 'tipo_documento'
        ]

    def create(self, validated_data):
        pasajero = Pasajero(**validated_data)
        pasajero.save()

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        return instance


class AvionSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Avion
        fields = [
            'pk', 'modelo', 'capacidad', 'filas', 'columnas',
        ]

    def create(self, validated_data):
        avion = Avion(**validated_data)
        avion.save()
        
        for fila in range(validated_data['filas']):
            # Determinar el tipo de asiento según la fila
            if fila == 0:  # Primera fila (índice 0)
                tipo_asiento = 'premium'
            elif fila == 1:  # Segunda fila (índice 1)
                tipo_asiento = 'ejecutivo'
            else:  # Resto de filas
                tipo_asiento = 'economico'
            
            for columna in range(validated_data['columnas']):
                Asiento.objects.create(
                    avion_id=avion,
                    numero=(fila * validated_data['columnas']) + columna + 1,  # Número secuencial
                    fila=str(fila + 1),  # Fila como string (1, 2, 3...)
                    columna=chr(65 + columna),  # Columna como letra (A, B, C...)
                    tipo=tipo_asiento,
                    estado='disponible'
                )

        return avion
    

class AsientoSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Asiento
        fields = [
            'pk', 'avion_id', 'numero', 'fila', 
            'columna', 'tipo', 'estado'
        ]
    
    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        return instance
        

class PasajeroSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Pasajero
        fields = [
            'pk', 'nombre', 'documento', 
            'email', 'telefono', 
            'fecha_nacimiento', 'tipo_documento'
        ]

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        return instance


class VueloSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Vuelo
        fields = [
            'pk', 'avion_id', 'origen', 'destino', 
            'fecha_salida', 'fecha_llegada', 'duracion', 
            'estado', 'precio_base'
        ]

    def create(self, validated_data):
        vuelo = Vuelo(**validated_data)
        vuelo.save()
        return vuelo  

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        return instance
    
class VueloForReservaSerializer(serializers.Serializer):
    destino = serializers.CharField(max_length=255)
    fecha_salida = serializers.DateTimeField()

class PasajeroForReservaSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=256)
    documento = serializers.CharField(max_length=25)

class AsientoForReservaSerializer(serializers.Serializer):
    numero = serializers.IntegerField()
    tipo = serializers.CharField(max_length=12)


# En serializers.py - ReservaSerializer
class ReservaSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Reserva
        fields = [
            'pk', 'vuelo_id', 'pasajero_id', 'asiento_id', 
            'fecha_reserva', 'estado', 'codigo_reserva', 'precio'
        ]
        read_only_fields = ['fecha_reserva', 'codigo_reserva']

    def validate(self, data):
        """Validaciones del serializer"""
        # Asegurarse de que los campos de relación sean objetos, no strings
        vuelo_id = data.get('vuelo_id')
        pasajero_id = data.get('pasajero_id')
        asiento_id = data.get('asiento_id')
        
        if self.instance is None:
            # VALIDACIÓN 1: Verificar que el asiento esté disponible
            if asiento_id:
                # asiento_id es un objeto Asiento, no un ID
                asiento = asiento_id
                if asiento.estado != 'disponible':
                    raise serializers.ValidationError(
                        f"El asiento {asiento.numero} ({asiento.fila}{asiento.columna}) no está disponible. Estado actual: {asiento.estado}"
                    )

            # VALIDACIÓN 2: Verificar que el asiento pertenezca al avión del vuelo
            if vuelo_id and asiento_id:
                vuelo = vuelo_id  # Es un objeto Vuelo
                asiento = asiento_id  # Es un objeto Asiento
                
                # Comparar el avión del vuelo con el avión del asiento
                if asiento.avion_id != vuelo.avion_id:
                    raise serializers.ValidationError(
                        f"El asiento {asiento.numero} ({asiento.fila}{asiento.columna}) no pertenece al avión del vuelo seleccionado. "
                        f"Vuelo: {vuelo.avion_id.modelo} | Asiento: {asiento.avion_id.modelo}"
                    )
                
        return data
    

    def create(self, validated_data):
        """Crear reserva con valores automáticos"""
        import uuid
        from datetime import datetime
        
        # Agregar campos automáticos que faltan
        validated_data['fecha_reserva'] = datetime.now()
        validated_data['codigo_reserva'] = str(uuid.uuid4())[:8].upper()
        
        # Establecer estado por defecto si no se proporciona
        if 'estado' not in validated_data:
            validated_data['estado'] = 'pendiente'
            
        # Establecer precio desde el vuelo si no se proporciona
        if 'precio' not in validated_data and 'vuelo_id' in validated_data:
            vuelo = validated_data['vuelo_id']
            validated_data['precio'] = vuelo.precio_base
        
        print(f" Creando reserva con datos: {validated_data}")
        
        # Crear la reserva
        reserva = Reserva.objects.create(**validated_data)
        
        print(f" Reserva creada: ID={reserva.id}, Código={reserva.codigo_reserva}")
        
        return reserva


    def update(self, instance, validated_data):
        # Campos válidos para actualización en el modelo Reserva
        valid_fields = ['vuelo_id', 'pasajero_id', 'asiento_id', 'estado', 'precio']
        
        for attr, value in validated_data.items():
            # Solo actualizar campos que están en la lista de campos válidos
            if attr in valid_fields and hasattr(instance, attr):
                setattr(instance, attr, value)
        instance.save()
        return instance


class BoletoSerializer(serializers.ModelSerializer):
    # Campos adicionales para mostrar información útil
    nombre_pasajero = serializers.SerializerMethodField()
    codigo_reserva = serializers.SerializerMethodField()
    
    class Meta:
        model = Boleto
        fields = [
            'pk', 'reserva_id', 'codigo_barra', 'fecha_emision', 'estado',
            'nombre_pasajero', 'codigo_reserva'
        ]
        read_only_fields = ['fecha_emision', 'codigo_barra']


    def validate(self, data):
        """Validaciones para crear boleto"""
        # Verificar que la reserva existe y está confirmada
        if 'reserva_id' in data:
            try:
                # Si reserva_id es un objeto, obtener su id
                if isinstance(data['reserva_id'], Reserva):
                    reserva = data['reserva_id']
                else:
                    reserva = Reserva.objects.get(pk=data['reserva_id'])
                    
                if reserva.estado != 'confirmada':
                    raise serializers.ValidationError(
                        f"No se puede emitir boleto. La reserva debe estar confirmada (estado actual: {reserva.estado})."
                    )
                
                # Verificar que la reserva no tenga ya un boleto
                if Boleto.objects.filter(reserva_id=reserva).exists():
                    raise serializers.ValidationError(
                        "Esta reserva ya tiene un boleto emitido."
                    )
                    
            except Reserva.DoesNotExist:
                raise serializers.ValidationError("La reserva especificada no existe.")
        
        return data

    def create(self, validated_data):
        import uuid
        from datetime import datetime
        
        # Generar código de barra único
        validated_data['codigo_barra'] = str(uuid.uuid4())[:8].upper()
        validated_data['fecha_emision'] = datetime.now()
        
        # Si no hay estado especificado, establecer 'emitido' por defecto
        if 'estado' not in validated_data:
            validated_data['estado'] = 'emitido'
        
        boleto = Boleto(**validated_data)
        boleto.save()
        return boleto

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance

    def get_nombre_pasajero(self, obj):
        """Obtener el nombre del pasajero asociado al boleto"""
        if obj.reserva_id and obj.reserva_id.pasajero_id:
            return obj.reserva_id.pasajero_id.nombre
        return None

    def get_codigo_reserva(self, obj):
        """Obtener el código de la reserva asociada al boleto"""
        if obj.reserva_id:
            return obj.reserva_id.codigo_reserva
        return None
