# Use from Python
<!-- agent-hint
covers: the plugin class OVOSAzureSTT and its methods
source: ovos_stt_plugin_azure/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: azure-request.md
-->

This page shows how to call the plugin without a running OpenVoiceOS assistant.
You need the installed package and an Azure AI Speech key.

The class is `OVOSAzureSTT` in the module `ovos_stt_plugin_azure`.
It takes the configuration keys of the plugin as a dictionary.

```python
from ovos_plugin_manager.utils.audio import AudioData
from ovos_stt_plugin_azure import OVOSAzureSTT

stt = OVOSAzureSTT({
    "key": "<your Azure AI Speech key>",
    "region": "westeurope",
    "profanity": "masked",
})
audio = AudioData.from_file("utterance.wav")

for text, confidence in stt.transcribe(audio, lang="en-US"):
    print(text, confidence)
```

`AudioData.from_file` reads a WAV, AIFF or FLAC file.

| Method | Result |
|---|---|
| `execute(audio, language=None)` | The text that Azure returns. |
| `transcribe(audio, lang=None)` | A list with one pair: the text and the confidence `1.0`. |
| `available_languages` | An empty set. |

The confidence is a constant of the plugin manager.
It is not a score from Azure.

---
[← Prev](azure-request.md) · [Home](index.md)
