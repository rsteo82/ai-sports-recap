import logging

from rest_framework.decorators import api_view
from rest_framework.response import Response

from .serializers import RecapRequest
from .service import build_recap


@api_view(["POST"])
def recap(request):
    req = RecapRequest(data=request.data)
    req.is_valid(raise_exception=True)
    try:
        return Response(build_recap(req.validated_data["game"], req.validated_data["style"]))
    except Exception:
        logging.exception("recap generation failed")
        return Response({"detail": "The recap could not be generated. Check the server log."}, status=502)
