Confirm the request scope, affected repositories, and acceptance criteria before implementation begins.

<slot name="triage_checklist" description="Team-specific checks to run during triage.">
  <default>
  Verify the target repository and confirm that requirements are unambiguous before handing off.
  </default>
</slot>

<choice name="issue_tracking" default="optional" description="Whether work must be linked to an issue tracker item.">
  <when value="required" description="Require a linked tracker issue before starting implementation.">
  Confirm a linked issue exists before moving to implementation. Pause and ask the requester if none is provided.
  </when>
  <when value="optional" description="Proceed even without a linked tracker issue.">
  Link an issue if one was supplied; otherwise proceed with the requester's brief.
  </when>
</choice>
