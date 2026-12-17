# Fix recipes for Canvas

Every tag and attribute here is on the list that Canvas's own code keeps when you save ([source](https://github.com/instructure/canvas-lms/blob/master/gems/canvas_sanitize/lib/canvas_sanitize/canvas_sanitize.rb)). Canvas removes scripts and most things not on that list.

## Pictures (A01, A02, W02, P03)

Ask what a student would lose if the picture vanished.

| Picture | Alt text |
|---|---|
| Decoration, divider, mood photo | Mark as decorative: `alt=""` |
| Photo that teaches | What matters here: "Cracked bark with sap running from two holes" |
| Chart | Type, subject and the point: "Line chart of enrollment, 2019 to 2025. It falls until 2021, then rises each year." Put the numbers in a table nearby |
| Complex diagram or map | Short alt text, plus the full description as text on the page |
| Picture of text | Type the text instead |
| Screenshot of steps | Put the steps in words. Alt text says which screen it is |
| Linked picture | Where the link goes |
| Quiz picture | What's visible, with no hint of the answer. If seeing it *is* the skill, ask the accessibility office for an equal task |

Keep it under about 150 characters. Don't start with "image of." Don't identify a real person from their face. Use the name only if the page or teacher gives it.

In Canvas: click the picture > Image Options > Alt Text.

## Headings (A03, A05, W01)

The page title is already Heading 1. Start the page at Heading 2 and go down one level at a time.

```html
<p><strong>What you will do</strong></p>     before
<h2>What you will do</h2>                    after
```

A bold phrase inside a sentence isn't a heading. Leave it.

## Links (A06, A07, A21)

```html
Read the syllabus <a href="...">here</a>.    before
Read the <a href="...">course syllabus</a>.  after
```

A vague link can pass if its sentence explains it. Rewriting takes less time than deciding. Say when it opens a file or video: "Week 3 slides (PowerPoint)."

## Tables (A08, A09, A10, A24, A25)

```html
<table>
  <caption>pH and temperature by site</caption>
  <thead><tr><th scope="col">Site</th><th scope="col">pH</th></tr></thead>
  <tbody><tr><th scope="row">Bridge</th><td>7.1</td></tr></tbody>
</table>
```

Merged cells confuse screen readers. Split the table, or repeat the value. If the table only places things side by side, use headings and paragraphs.

## Lists (A22)

Select the lines and use the list button. Typed dashes and numbers aren't announced as a list.

## Color (A11, A12)

Normal text needs 4.5 to 1. Large text (about 24 pixels, or 19 bold) needs 3 to 1. The fixer picks the nearest shade that passes and keeps the hue. Check it against the school's palette.

Add a word or symbol anywhere color carries meaning: "Items in red are required" becomes "Required" next to each item.

## Embeds (A14, A26, A27)

```html
<iframe title="Video: how to take a water sample" src="..."></iframe>
```

Turn off autoplay. Put a normal link under each embed as a backup. Then try it with only a keyboard.

## Math (A23)

Use the Canvas equation editor. It keeps the math readable by screen readers. Pictures of equations don't. For a page full of math pictures, retype the ones in graded work first, and have the teacher check each one.

## Another language (A20)

```html
<p lang="es">Lea las instrucciones antes de empezar.</p>
```

This tells a screen reader to switch its pronunciation. Mark passages, not names or words English has borrowed.

## Quizzes

- Avoid question types that only work by dragging, hovering or clicking a picture, unless you've tested them with a keyboard or there's an equal choice.
- Extra time is set per student (Moderate This Quiz, or Moderate in New Quizzes). That's an accommodation. It doesn't replace accessible questions.

## Five habits for new content

1. Use the heading and list buttons, never bold text or typed dashes.
2. Write alt text when you add the picture.
3. Name links by where they go.
4. Make a Canvas page before you make a PDF.
5. Don't post a video until its captions are right.

## Sources

- W3C alt text decision tree: https://www.w3.org/WAI/tutorials/images/decision-tree/
- W3C tables tutorial: https://www.w3.org/WAI/tutorials/tables/
- W3C headings: https://www.w3.org/WAI/tutorials/page-structure/headings/
- WCAG 2.1 with explanations: https://www.w3.org/WAI/WCAG21/Understanding/
