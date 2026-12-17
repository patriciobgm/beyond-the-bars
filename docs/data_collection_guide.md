# Data Collection Guide

1. Select one publicly viewable battle for a defensible academic reason; record its title and original YouTube URL in settings. Do not download an existing transcript.
2. Listen with headphones and personally transcribe at least one complete round from each rapper. Preserve Filipino, English, Taglish, slang, contractions, fillers that belong to the bar, and exact chronological performance order.
3. Put one performance bar per CSV row. Assign a globally increasing `sequence_id`. Restart `bar_number` at 1 for each rapper and round. Add `MM:SS` timestamps when possible.
4. Replay uncertain portions at reduced speed. Mark uncertainties in research notes rather than silently inventing wording. Have a second listener check the transcript if permitted.
5. Keep the researcher transcript outside version control if copyright or course rules require it. Never replace original wording with cleaned text; preprocessing creates a separate column.
6. Set exact rapper names in `settings.json`, run the CLI, correct validation errors, and spot-check `preprocessed_bars.csv` against the source video.

Document transcription date, segmentation rule, difficult audio/code-switching choices, validation procedure, and any omitted material. You are responsible for permission, quotation limits, attribution, and institutional research rules.
