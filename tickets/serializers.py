from rest_framework import serializers
from .models import Ticket


class TicketSerializer(serializers.ModelSerializer):

    class Meta:
        model = Ticket

        fields = [
            "id",
            "title",
            "description",
            "status",
            "priority",
            "created_by",
            "assigned_to",
            "team",
            "created_at",
            "updated_at"
        ]

        read_only_fields = [
            "id",
            "status",
            "created_by",
            "assigned_to",
            "team",
            "created_at",
            "updated_at"
        ]
    def validate_title(self, value):

        value = value.strip()

        if len(value) < 5:
            raise serializers.ValidationError(
                "Title must contain at least 5 characters."
            )

        return value


    def validate_description(self, value):

        value = value.strip()

        if len(value) < 20:
            raise serializers.ValidationError(
                "Description must contain at least 20 characters."
            )

        return value    
    
    def validate(self, attrs):

        priority = attrs.get("priority",getattr(self.instance, "priority", Ticket.Priority.MEDIUM))
        description = attrs.get("description",getattr(self.instance, "description", ""))

        if priority == "CRITICAL" and len(description) < 50:
            raise serializers.ValidationError({
                "description": (
                    "Critical tickets require a description "
                    "of at least 50 characters."
                )
            })

        return attrs
    
class TicketAssignmentSerializer(serializers.Serializer):

    agent_id = serializers.IntegerField(min_value=1)

    team_id = serializers.IntegerField(min_value=1)


class TicketStatusSerializer(serializers.Serializer):

    status = serializers.ChoiceField(
        choices=Ticket.Status.choices
    )    