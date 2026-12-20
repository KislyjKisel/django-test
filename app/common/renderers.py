from pydantic import BaseModel
from rest_framework.renderers import JSONRenderer
from rest_framework.utils.encoders import JSONEncoder


class PydanticJSONEncoder(JSONEncoder):
    def default(self, obj):
        if isinstance(obj, BaseModel):
            return obj.model_dump(mode="json")
        return super().default(obj)


class PydanticJSONRenderer(JSONRenderer):
    encoder_class = PydanticJSONEncoder
