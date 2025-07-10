
# Stelle sicher, dass UTF-8 verwendet wird
export LANG="en_US.UTF-8"
export LC_ALL="en_US.UTF-8"

# Verifies that the GitLab Personal Access Token is set as an environment variable.
#
# Required:
#   GITLAB_EXTRACTOR_TOKEN: Token with at least 'read_api' scope.
#
#   Exits the script if the token is not provided.

if [ -z "$GITLAB_EXTRACTOR_TOKEN" ]; then
  echo " Please set the environment variable GITLAB_EXTRACTOR_TOKEN first."
  exit 1
fi

# Configuration for the report:
#  GROUP:        The GitLab group full path
#  START_DATE:   Start of the sprint time range
#  END_DATE:     End of the sprint time range
#  REPORT_FILE:  Path to the final sprint report output file

GROUP="projekt2025-h-hauk-betreuungsintelligenz"
START_DATE="2025-06-21"
END_DATE="2025-07-18"
REPORT_FILE="Projektabrechnung/sprint3-Projektbericht.adoc"

# Writes the header section for the AsciiDoc sprint report
# Includes:
#   - Issue base path for link generation
#   - Title and Table of Contents configuration

echo ":issues-base: ../../issues/" > "$REPORT_FILE"
echo "" >> "$REPORT_FILE"
echo "= Projektbericht 3. Sprint" >> "$REPORT_FILE"
echo ":toc:" >> "$REPORT_FILE"
echo ":toc-title:" >> "$REPORT_FILE"
echo "" >> "$REPORT_FILE"

# Defines GitLab usernames and their roles within the team.
# Format: [username]="Full Name (Role)"

declare -A MEMBERS=(
  [daniel.kretschmer]="Daniel Kretschmer|Scrum Master"
  [florian.wolf.1]="Florian Wolf|Product Owner"
  [mose.schmiedel]="Mose Schmiedel|Technical Lead"
  [parnian.hajian]="Parnian Hajian|Developer"
  [matthes.boettcher]="Matthes Böttcher|Developer"
  [kevin.viehweger]="Kevin Viehweger|Developer"
  [julia.liese]="Julia Liese|Developer"
  [jakob.glueck]="Jakob Glück|Developer"
  [ramon.hinke]="Ramón Hinke|Developer"
  [wanda.silberhorn]="Wanda Silberhorn|Developer"
  [benjamin.klopf]="Benjamin Klopf|Developer"
  [jonas.schwabe]="Jonas Schwabe|Developer"
  [mohammed_ahmed_ali.omar]="Mohammed Ahmed Ali Omar|Developer"
  [ahmad.al_khatib]="Ahmad Al Khatib|Developer"
  [judith.schmiedchen]="Judith Schmiedchen|Developer"
  [yannick.poitzsch]="Yannick Poitzsch|Developer"
  [mate_karoly.varadi]="Máté Károly Varadi|Developer"
)

# Iterates through all team members and generates individual timelog reports
# For each user:
#   - Executes the GitLab timelog extractor
#   - Filters timelogs by username and date range
#   - Groups by summary
#   - Writes result to temporary output file
#   - Appends it to the report only if data is available

for USERNAME in "${!MEMBERS[@]}"; do
  IFS='|' read -r FULL_NAME ROLE <<< "${MEMBERS[$USERNAME]}"
  DISPLAY_NAME="$FULL_NAME ($ROLE)"
  echo "Generating report for $DISPLAY_NAME..."

  uv run gitlab-extractor.py timelogs \
    --group "$GROUP" \
    --username "$USERNAME" \
    --start-date "$START_DATE" \
    --end-date "$END_DATE" \
    --group-by summary \
    --access-token "$GITLAB_EXTRACTOR_TOKEN" \
    > temp_output.adoc

  if grep -q "Recorded time effort" temp_output.adoc || grep -q "Erfasster Zeitaufwand" temp_output.adoc; then
    echo -e "== $DISPLAY_NAME\n" >> "$REPORT_FILE"
    cat temp_output.adoc >> "$REPORT_FILE"
    echo "" >> "$REPORT_FILE"
  else
    echo " No timelog data for $DISPLAY_NAME or request failed."
  fi
done

# Clean up temp file
rm -f temp_output.adoc
echo " Sprint 3 report written to: $REPORT_FILE"
