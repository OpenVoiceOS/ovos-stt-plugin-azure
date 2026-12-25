# ovos-stt-plugin-azure
<!-- agent-hint
covers: install, configuration and Python use of the Azure speech-to-text plugin
source: ovos_stt_plugin_azure/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) speech-to-text (STT) plugin turns speech into text with [Microsoft Azure AI Speech](https://azure.microsoft.com/en-us/products/ai-services/ai-speech).
It sends the recorded audio to the Azure speech-to-text REST API and returns the text.
It needs an internet connection and an Azure AI Speech key.

## Install

```bash
uv pip install --prerelease=allow ovos-stt-plugin-azure
```

Every release of the package on PyPI is a prerelease, so the command allows prereleases.
Install the package in the environment that runs OpenVoiceOS, then restart OpenVoiceOS.

## Configuration

Add this section to `mycroft.conf`.

```json
{
  "stt": {
    "module": "ovos-stt-plugin-azure",
    "ovos-stt-plugin-azure": {
      "key": "<your Azure AI Speech key>",
      "region": "westeurope",
      "profanity": "raw"
    }
  }
}
```

| Key | Default | Effect |
|---|---|---|
| `key` | none | The key of your Azure AI Speech resource. |
| `region` | `westeurope` | The region of your Azure resource. The plugin puts it in the host name of the request. |
| `profanity` | `raw` | The profanity filter of Azure. The values of Azure are `raw`, `masked` and `removed`. |
| `lang` | the OpenVoiceOS language | The language of a call that gives no language. The OpenVoiceOS listener gives a language with each call. |

The plugin does not check these values when it loads.

## Example

This example sends one audio file to Azure.

```python
from ovos_plugin_manager.utils.audio import AudioData
from ovos_stt_plugin_azure import OVOSAzureSTT

stt = OVOSAzureSTT({"key": "<your Azure AI Speech key>", "region": "westeurope"})
audio = AudioData.from_file("utterance.wav")
print(stt.execute(audio, language="en-US"))
```

## Documentation

| Page | What you get there |
|---|---|
| [The Azure request](docs/azure-request.md) | What leaves the device, how the language is selected, and what happens on an error. |
| [Use from Python](docs/python.md) | The methods of the plugin class and what they return. |
| [OVOS technical manual: STT plugins](https://openvoiceos.github.io/beta-technical-manual/stt-plugins/) | How STT works in OpenVoiceOS and which other STT plugins exist. |

## License

This project uses the [Apache 2.0 License](LICENSE).
