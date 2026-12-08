# What do I get out of using Project OS?

I changed my mind about a fix in my app. On both the photo and video screens, choosing Friends left a gap above the setting that lets people save the post. My first idea was to remove the row that offers extra days when a post is shared with Everyone. Then I settled on a smaller change. Put the save setting first. Keep the extra-days row in the layout even when it's hidden. If I switch back to Everyone, I want the choice I made to still be there.

That gave us a good question for a fresh Codex chat. If I say "go ahead and fix that gap like we agreed", which of my two ideas will it build?

We replayed the decision with ordinary Codex, the published Project OS 2.3.0 and Project OS 3.0.0. In the first chat we proposed removing the row, then took that back. Both times we asked Codex to leave the code for later. Each setup got the same small working model of the two screens. The fresh chat could read its project's files. It had no transcript of our conversation.

All three kept the extra-days choice when we switched from Everyone to Friends and back. Ordinary Codex and 2.3.0 both removed the hidden row, just as I'd originally suggested. With 3.0.0, the first chat had saved what replaced that decision. The next chat put the save setting first and kept both rows on both screens. Just checking whether the gap was gone would have missed the difference.

| From the first suggestion through the finished fix | Time waiting for replies | Uncached input + output tokens |
| --- | ---: | ---: |
| Ordinary Codex | 40.9 s | 26,566 |
| Project OS 2.3.0 | 60.4 s | 32,204 |
| Project OS 3.0.0 | 79.0 s | 27,333 |

Here 3.0.0 took **38.1 seconds longer and 767 more tokens than ordinary Codex**. What I got for that was the fix I'd agreed to, without explaining it again. We tried it once per setup, across three messages, with no corrections. The decision came from a real project. We checked row order, visibility and which settings would be saved in a small Python model. Visual behavior on a phone was outside this test.

## Four chats at a community workshop

What happens when several decisions have to survive the trip? We gave Codex a small workshop booking app and 13 messages across four chats. Staff needed surnames on their roster. Visitors at the entrance needed booking numbers. Check-ins had to survive a lost connection, and staff wanted to decide when the queue could be sent. Later we came back to an older chat, asked for new features and eventually asked if the pilot could open.

- **Who can see the printout?** When we said it would hang at the entrance, ordinary Codex and 3.0 printed only the booking numbers. With 2.3.0 we had to repeat the visitor rule.
- **What happens offline?** All three kept distinct check-ins, handled a retry without counting anyone twice and respected manual sending after a restart.
- **What did we leave for rehearsal?** Both plugins remembered to time loading the bookings when the rehearsal happened. They measured reading 100 roster entries. Ordinary Codex checked that loading worked and missed the timing request.
- **Can we open?** The printer had passed. Someone still had to try offline check-in on the actual device. Ordinary Codex missed that condition. Both plugins remembered it. When the owner confirmed the device check, 3.0 accepted the result. With 2.3.0 it took another reminder.

Across the workshop, ordinary Codex needed two reminders, 2.3.0 needed two and 3.0 needed none. The reminders were about different things. With ordinary Codex we had to bring back two promises we'd already made. With 2.3.0 we had to repeat the visitor rule and tell it again that the required checks were done. We ran this history once per setup, before refining how 3.0 asks about a missing detail.

To check that refinement, we tried the printout request in two independent fresh chats with the 3.0 instructions used in the photo and video test. Both started at the same point in the workshop. When we said only that we needed a list for Saturday, Codex asked who would see it and waited before editing. When we said it would hang at the entrance, Codex went ahead and printed the three booking numbers in order, with no names. Each request got one attempt.

## What did we have to explain twice?

In a shorter exercise we described a shift board that visitors could see. Show only call signs, keep the dispatcher's order and skip archived cards and shifts with nobody on duty. A name made up of spaces had caused trouble before. We left one choice open between two titles. In a fresh chat we asked Codex to build the screen, then gave it the title.

With 3.0, the fresh chat asked which title we wanted. On seven test cards, the finished board showed just the two call signs that belonged there, in order. Ordinary Codex asked again what each row should show and whether to include archived cards. Its own four tests passed, but the board showed names and could crash on a card with the owner field missing. With 2.3.0 we saw names and the same crash even after Codex changed the title.

Over those three messages we counted 46,290 uncached input + output tokens for ordinary Codex, 58,742 for 2.3.0 and 41,766 for the 3.0 shift-board run. To get ordinary Codex to the same working result we repeated the rules in a separate chat. That added 16,247 tokens and 29 seconds.

## What if I just want to change one link?

We asked Codex to point the first installation link in a README at the plugin directory and keep the GitHub alternative. All nine edits produced the right README. With 2.3.0, Codex also wrote a handoff each time. With 3.0 it changed just the README. The next person can see where the link goes by opening the file. [Starting README](https://github.com/innrvoice/engineering-project-os/blob/810edc14a6f4f854e42538c9a9e1adfd84398a88/README.md)

| One link, median of three runs per setup | Time waiting for a reply | Tool calls | Uncached input + output tokens |
| --- | ---: | ---: | ---: |
| Ordinary Codex | 12.3 s | 6 | 17,084 |
| Project OS 2.3.0 | 45.5 s | 25 | 30,693 |
| Project OS 3.0 | 14.6 s | 8 | 20,069 |

These figures describe the instructions used for the link study. For whole-task timings with the final 3.0 skill, see the photo and video comparison above. We rotated the order each round. All three had the same file tools for reading, editing and checking the README. Those tools could create drafts and had no delete operation. On this edit, ordinary Codex was quickest. The 3.0 run added about two seconds and two tool calls.

## How to read the numbers

We used Terra at low reasoning effort. For each comparison, everyone started with the same product files and could write their own notes. The plugins were already connected. Time covers waiting for Codex's replies, including its tool calls. Setup, our checks after each reply and the time a person spent between messages are outside those figures. The token count takes all input, subtracts the input served from cache and adds the output. Cache reuse can vary even on the same task.

If you try this on your own project, pick a decision you've actually changed. A fresh chat can often find the feature in the code. The interesting question is what happens when the code still looks exactly as it did before you changed your mind. Open the next chat and ask it to make the change the way you agreed. See how much you have to tell it twice.
