"""Chuyển audio MP3 của xKiro thành các frame PCM cho Pipecat."""

from __future__ import annotations

import asyncio
import io
from collections.abc import AsyncGenerator

import av
import httpx
from pipecat.frames.frames import ErrorFrame, Frame, TTSAudioRawFrame
from pipecat.services.settings import TTSSettings
from pipecat.services.tts_service import TTSService

from .config import XKIRO_BASE_URL

SAMPLE_RATE = 24_000


def _decode_mp3(audio: bytes) -> bytes:
    resampler = av.AudioResampler(format="s16", layout="mono", rate=SAMPLE_RATE)
    decoded: list[bytes] = []
    with av.open(io.BytesIO(audio), format="mp3") as container:
        for frame in container.decode(audio=0):
            decoded.extend(pcm.to_ndarray().tobytes() for pcm in resampler.resample(frame))
    decoded.extend(pcm.to_ndarray().tobytes() for pcm in resampler.resample(None))
    return b"".join(decoded)


class XKiroTTSService(TTSService):
    def __init__(self, *, api_key: str, model: str, voice: str, speed: float):
        super().__init__(
            sample_rate=SAMPLE_RATE,
            push_start_frame=True,
            push_stop_frames=True,
            settings=TTSSettings(model=model, voice=voice, language=None),
        )
        self._api_key = api_key
        self._speed = speed

    def can_generate_metrics(self) -> bool:
        return True

    async def run_tts(self, text: str, context_id: str) -> AsyncGenerator[Frame, None]:
        try:
            async with httpx.AsyncClient(
                base_url=XKIRO_BASE_URL,
                headers={"Authorization": f"Bearer {self._api_key}"},
                timeout=45,
            ) as client:
                response = await client.post(
                    "audio/speech",
                    json={
                        "input": text,
                        "model": self._settings.model,
                        "voice": self._settings.voice,
                        "speed": self._speed,
                        "response_format": "mp3",
                    },
                )
                response.raise_for_status()
            audio = await asyncio.to_thread(_decode_mp3, response.content)
        except httpx.HTTPStatusError as exc:
            yield ErrorFrame(error=f"xKiro TTS HTTP {exc.response.status_code}")
            return
        except (httpx.RequestError, av.FFmpegError) as exc:
            yield ErrorFrame(error=f"xKiro TTS: {type(exc).__name__}")
            return
        if not audio:
            yield ErrorFrame(error="xKiro TTS trả về âm thanh rỗng")
            return

        await self.start_tts_usage_metrics(text)
        await self.stop_ttfb_metrics()
        yield TTSAudioRawFrame(audio, SAMPLE_RATE, 1, context_id=context_id)
