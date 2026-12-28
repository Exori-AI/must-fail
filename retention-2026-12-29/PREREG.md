# Does early watching go with later views? Written before anyone pulled the data

28 December 2026. In July I wrote in public that for our short videos "retention was the leading indicator; views followed". In November I tested it on 22 Shorts and saw nothing, but 22 is too few to rule much out ([retention-2026-11-21](../retention-2026-11-21)). This is the same question with more videos, and none from November's file.

**Videos:** every YouTube Short of ours published from 2026-11-12 to 2026-12-20, days 1 to 7 each, from the YouTube Analytics API. Left out: a video with a day missing, under 10 views on day 1, or no watch share on day 1 (the API gives 0 when a day has very few views). The script prints each one with the reason.

**The one test that counts:** the rank correlation between the average share watched on day 1 and the views on days 2 to 7 added up, with day-1 views held fixed. Day-1 views are held fixed because a video that starts big tends to stay big, and that alone could look like a link. Two-sided p from 10,000 shuffles.

- p under .05 and positive: SUPPORTED. The July sentence gets a source, for our channel.
- p under .05 and negative: OPPOSITE.
- anything else: NOT SHOWN, with the size of link this many videos could have missed.
- under 40 videos: TOO FEW, no verdict.

**Printed for information, never the verdict:** the same with nothing held fixed, without the biggest video, and with length held fixed (people finish a larger share of a short video).

**My guess:** positive but small, somewhere between 0 and +0.25. I give SUPPORTED 35%.

**What it can't show:** that watching causes views. It is one small channel, and the API doesn't give us how often a video was shown or swiped away.

`python3 check.py --selftest` runs the script on made-up data: no link planted, a link planted, a reversed one, and one where only day-1 views are at work. In that last one a plain correlation sees a link that isn't there in 200 of 200 sets, and this one in 6.

If the data file needs a change to the script, the change gets its own commit and is named in the result.
