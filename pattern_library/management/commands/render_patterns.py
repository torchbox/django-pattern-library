from pathlib import Path
from typing import TypedDict, Unpack, cast

from django.core.management.base import BaseCommand, CommandError, CommandParser
from django.http import HttpRequest
from django.template.loader import render_to_string
from django.test.client import RequestFactory
from django.utils.safestring import mark_safe

from pattern_library import get_base_template_names, get_pattern_base_template_name
from pattern_library.utils import (
    PatternGroup,
    get_pattern_context,
    get_renderer,
    render_pattern,
)


class _RenderOptions(TypedDict):
    verbosity: int
    dry_run: bool
    wrap_fragments: bool
    output_dir: str


class Command(BaseCommand):
    """Export the configured catalogue to a directory of HTML files."""

    help = "Renders all django-pattern-library patterns to HTML files, in a directory structure."

    def add_arguments(self, parser: CommandParser) -> None:
        """Configure the destination, dry run and fragment wrapping options."""
        super().add_arguments(parser)
        parser.add_argument(
            "--output",
            "-o",
            action="store",
            dest="output_dir",
            default="dpl-rendered-patterns",
            help="Directory where to render your patterns",
            type=str,
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Render the patterns without writing them to disk.",
        )
        parser.add_argument(
            "--wrap-fragments",
            action="store_true",
            help="Render fragment patterns wrapped in the base template.",
        )

    def handle(self, **options: Unpack[_RenderOptions]) -> None:
        """Visit all patterns and report failures together at the end."""
        self.verbosity = options["verbosity"]
        self.dry_run = options["dry_run"]
        self.wrap_fragments = options["wrap_fragments"]
        self.output_dir = options["output_dir"]

        renderer = get_renderer()
        self.failure_count = 0
        templates = renderer.get_pattern_templates(on_error=self.report_failure)

        factory = RequestFactory()
        request = factory.get("/")

        if self.verbosity >= 2:
            if self.dry_run:
                self.stderr.write(
                    f"Target directory: {self.output_dir}. Dry run, not writing files to disk"
                )
            else:
                self.stderr.write(f"Target directory: {self.output_dir}")

            if self.wrap_fragments:
                self.stderr.write("Writing fragment patterns wrapped in base template")

        # Resolve the output dir according to the directory the command is run from.
        parent_dir = Path.cwd().joinpath(self.output_dir)

        if not self.dry_run:
            parent_dir.mkdir(exist_ok=True)

        self.render_group(request, parent_dir, templates)
        if self.failure_count:
            raise CommandError(f"Failed to render {self.failure_count} pattern(s).")

    def report_failure(self, template_name: str, error: Exception) -> None:
        """Record one failed template and write the reason to stderr."""
        self.failure_count += 1
        self.stderr.write(f"{template_name}: {type(error).__name__}: {error}")

    def render_group(
        self, request: HttpRequest, parent_dir: Path, pattern_templates: PatternGroup
    ) -> None:
        """Render the current group before processing its child directories."""
        for template in pattern_templates["templates_stored"]:
            if self.verbosity >= 2:
                self.stderr.write(f"Pattern: {template.pattern_filename}")
            if self.verbosity >= 1:
                self.stderr.write(template.origin.template_name)

            render_path = parent_dir.joinpath(template.pattern_filename)
            try:
                rendered_pattern = self.render_pattern(
                    request, template.origin.template_name
                )
            except Exception as error:  # noqa: BLE001 - collect each rendering error for the batch
                self.report_failure(template.origin.template_name, error)
                continue

            if self.dry_run:
                if self.verbosity >= 2:
                    self.stdout.write(rendered_pattern)
            else:
                render_path.write_text(rendered_pattern)

        for pattern_type_group, subgroup in pattern_templates[
            "template_groups"
        ].items():
            if self.verbosity >= 2:
                self.stderr.write(f"Group: {pattern_type_group}")
            group_parent = parent_dir.joinpath(pattern_type_group)
            if not self.dry_run:
                group_parent.mkdir(exist_ok=True)
            self.render_group(request, group_parent, subgroup)

    def render_pattern(self, request: HttpRequest, pattern_template_name: str) -> str:
        """Render one pattern and optionally wrap fragments in the configured base."""
        if not self.wrap_fragments:
            return render_pattern(request, pattern_template_name)

        ancestors = []
        rendered_pattern = render_pattern(
            request, pattern_template_name, ancestors=ancestors
        )
        if set(ancestors).isdisjoint(get_base_template_names()):
            base_template = get_pattern_base_template_name()
            context = get_pattern_context(base_template)
            context["pattern_library_rendered_pattern"] = mark_safe(rendered_pattern)  # noqa: S308 - rendered template HTML
            return cast(
                str, render_to_string(base_template, request=request, context=context)
            )
        else:
            return rendered_pattern
