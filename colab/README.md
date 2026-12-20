# Free AI video on Google Colab

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ahsonali2526-svg/Open-Generative-AI/blob/main/colab/free-video-wan.ipynb)

`free-video-wan.ipynb` makes short AI videos from a text prompt on the free T4 GPU that Google Colab lends you. It needs no API key and costs nothing. It uses the open **Wan 2.1 text-to-video 1.3B** model, downloaded from its official Hugging Face page ([Wan-AI/Wan2.1-T2V-1.3B-Diffusers](https://huggingface.co/Wan-AI/Wan2.1-T2V-1.3B-Diffusers), Apache 2.0).

## How to run it

1. Press the **Open in Colab** button above and sign in with your Google account.
2. Menu **Runtime → Change runtime type → T4 GPU → Save**.
3. Menu **Runtime → Run all**. If Colab warns that the notebook is from GitHub, press **Run anyway**.
4. Step 1 downloads the model (about 28 GB, once per session).
5. In **Step 2**, type a prompt, pick portrait or landscape, length (1 to 5 seconds) and quality, and press ▶.
6. **Step 3** plays the video and downloads it. Tick `save_to_drive` to also keep it in a Google Drive folder called *AI videos* (best on a phone).

For the next video, change the prompt and run Step 2 and Step 3 again.

## What to expect

- 480p video at 16 frames per second, up to 5 seconds, portrait 480×832, landscape 832×480 or square 624×624.
- Short clips and fewer steps are much faster. A 5-second clip at 50 steps can take half an hour on the free card.
- Free Colab limits GPU time per day and disconnects idle sessions. Google doesn't publish exact numbers. If no GPU is available, try again later.
- The free T4 doesn't have room for the 11 GB text encoder and the video model at once, so the notebook reads the prompt first, frees that memory, then makes the video. Changing only the seed or settings skips the prompt step.

## Why Wan 2.1 1.3B

It needs about 8 GB of graphics memory, so it fits the free T4. Larger open models such as Wan 2.2 5B (24 GB with offloading at 720p) or the 14B models don't fit or would be far too slow there.
