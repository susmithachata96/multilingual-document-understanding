# Language Detection Robustness Experiment

## Scope

This exploratory experiment evaluates 21 manually constructed samples covering native-script short text, Latin transliteration, mixed-script text, and numeric business text.

It is separate from the original 60-sample benchmark. Mixed-script samples have no single expected-language label and are not included in accuracy calculations.

## Results by category

| Category | Samples with expected labels | Correct | Accuracy | Raw score range |
|---|---:|---:|---:|---:|
| mixed_script | 0 | 0 | Not applicable | 0.434111-0.954320 |
| native_short | 4 | 4 | 100.00% | 0.708086-1.000050 |
| numeric_business | 3 | 3 | 100.00% | 0.451822-0.997085 |
| transliteration | 8 | 0 | 0.00% | 0.157611-0.673822 |

## Mixed-script predictions

Mixed-script samples: 6. These have no single expected language, so no accuracy is reported.

- `en`: 2
- `hi`: 2
- `te`: 2

## Interpretation

- Native-script short Hindi and Telugu samples were correctly identified in this small exploratory set.
- Latin transliteration of Hindi and Telugu was not reliably identified.
- Numeric business-English samples were identified as English in this set.
- Mixed-script inputs received one dominant-language prediction; this does not establish reliable code-mixed language identification.
- Raw fastText model scores are reported as model scores, not calibrated confidence values.

## Limitations

- Only 21 manually constructed samples were evaluated.
- Results are exploratory and are not representative of production traffic.
- The experiment does not establish generalisation to all transliterations, code-mixed documents, dialects, or document lengths.
- Mixed-script predictions cannot be scored as ordinary single-label accuracy.
- The original 60-sample benchmark remains the separate primary benchmark.

## Reproduction

From the repository root:

```powershell
.\.venv\Scripts\python.exe experiments/language_detection_robustness.py
```
