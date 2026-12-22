Implement the confirmed change on a dedicated branch, run the repository's tests and linters, and open a draft pull request.

<slot name="verification_commands" description="Repository-specific build, lint, or test commands to run.">
  <default>
  Run the repository's documented test and lint suite and report exact commands and results.
  </default>
</slot>

<choice name="visual_verification" default="opt_in" description="When to capture screenshots or recordings for UI changes.">
  <when value="always" description="Always capture visual proof for UI changes.">
  Capture screenshots or a recording for every user-facing UI change and attach them to the pull request.
  </when>
  <when value="opt_in" description="Capture visual proof only when requested.">
  Capture visual proof only when the request asks for it.
  </when>
</choice>
