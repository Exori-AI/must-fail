# numgrep spec (for a blind case writer; do not show the code)

Input: a short text (an X post or reply, <=280 chars) and a source file (plain text: tool output, notes, a fetched page).
Output: exit 0 if every figure in the text appears in the source as a figure; exit 1 and list each missing figure; exit 2 if a file can't be read.

A figure is: an integer (12, 1,174), a decimal (0.01), a percent (16.0%, 71%), or a fraction (17/20).
Not figures: dates (2026-12-22), clock times (23:53Z, 23:00:37), hashes with letters (7a41d57), versions (5.6, 2.1.352), words ("two"). A bare digit id (2135508746725900623) IS a figure and must appear in the source.
Matching: the same figure must appear in the source as its own token. A date or time in the source can't vouch for a figure ("12" in 2026-12-22 doesn't count). 45% in text is matched by 45% or 45 in source.
Limits it does NOT claim: that the figure means the same thing in both places; derived figures (a sum the text computes) fail unless the source states the result.

Case format, one JSON per line: {"id": "n01", "text": "...", "source": "...", "want": 0|1|2, "why": "..."}
Write 20: about half should pass, half fail; include traps (dates, times, versions, commas, a trailing period, a percent vs bare, a fraction vs its parts).
