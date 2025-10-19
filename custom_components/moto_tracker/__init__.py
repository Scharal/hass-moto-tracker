import logging
import os
from homeassistant.core import HomeAssistant
from homeassistant.components.http import HomeAssistantView

_LOGGER = logging.getLogger(__name__)

async def async_setup(hass: HomeAssistant, config):
    base_path = hass.config.path("moto_tracker")
    os.makedirs(base_path, exist_ok=True)

    hass.http.register_view(GpxUploadView(base_path))
    hass.http.register_view(GpxListView(base_path))
    hass.http.register_view(GpxRawView(base_path))

    _LOGGER.info("Moto Tracker initialized at %s", base_path)
    return True


class GpxUploadView(HomeAssistantView):
    url = "/api/moto_tracker/upload"
    name = "api:moto_tracker:upload"
    requires_auth = True

    def __init__(self, base_path):
        self.base_path = base_path

    async def post(self, request):
        data = await request.post()
        file = data.get("file")
        filename = file.filename
        filepath = os.path.join(self.base_path, filename)
        with open(filepath, "wb") as f:
            f.write(file.file.read())
        return self.json({"status": "ok", "file": filename})


class GpxListView(HomeAssistantView):
    url = "/api/moto_tracker/list"
    name = "api:moto_tracker:list"
    requires_auth = True

    def __init__(self, base_path):
        self.base_path = base_path

    async def get(self, request):
        files = [f for f in os.listdir(self.base_path) if f.endswith(".gpx")]
        return self.json(files)


class GpxRawView(HomeAssistantView):
    url = r"/api/moto_tracker/raw/{filename:.+}"
    name = "api:moto_tracker:raw"
    requires_auth = True

    def __init__(self, base_path):
        self.base_path = base_path

    async def get(self, request, filename):
        filepath = os.path.join(self.base_path, filename)
        if not os.path.exists(filepath):
            return self.json({"error": "file not found"}, status_code=404)
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        return request.Response(text=content, content_type="application/gpx+xml")
