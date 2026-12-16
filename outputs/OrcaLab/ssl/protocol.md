# Run 01 — fixed evaluation

Fit one 20-epoch contrastive encoder. Only use the final checkpoint. Train on 1.28 s windows from the existing NOAA collection and the AWS Sep 21 2019 audio. Training can access unlabeled spectrograms and unmarked training backgrounds. Exclude all SFU catalog and 2021 audio. No tuning on scores.

Primary comparison is nearest SFU reference by cosine for the 2021 AWS events whose annotation starts with an S-number. Exclude uncertain, overlapping or sequence annotations and unsupported labels. Include faint examples. Keep original ambient sound. Use a centered 1.28 s crop or reflection padding for both models. For Perch use its normal five-second zero padding. Score top one call type and mean per-class recall. Secondary comparisons use equal-RMS addition of an unmarked portion of the same 2021 file and synthetic pink noise, seed 915. Score prediction stability and retrieval of the exact original from the field set separately. Unmarked audio may contain calls.

Check 320, 640 and 1280 ms input lengths on the custom model, with the same endpoints and labels. These are diagnostic, never used to select a new winner. One encounter and a public label list seen before coding preclude independent confirmation. Keep every scored row. An outside custodian is required for a blind challenge.
