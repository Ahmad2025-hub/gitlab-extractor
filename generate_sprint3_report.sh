# Ensure UTF-8 encoding
export LANG="en_US.UTF-8"
export LC_ALL="en_US.UTF-8"

# Check if the GitLab token is set
if [ -z "$GITLAB_EXTRACTOR_TOKEN" ]; then
  echo "Please set the environment variable GITLAB_EXTRACTOR_TOKEN."
  exit 1
fi

# Install Python dependencies
echo "Installing dependencies from requirements.txt..."
pip install --upgrade pip
pip install -r requirements.txt || { echo "Failed to install dependencies"; exit 1; }

# Configuration
GROUP="projekt2025-h-hauk-betreuungsintelligenz"
START_DATE="2025-06-21"
END_DATE="2025-07-18"
REPORT_FILE="Projektabrechnung/sprint3-Projektbericht.adoc"
USER_LIST_FILE="user_list.txt"

# Write AsciiDoc header
echo ":issues-base: ../../issues/" > "$REPORT_FILE"
echo "" >> "$REPORT_FILE"
echo "= Projektbericht 3. Sprint" >> "$REPORT_FILE"
echo ":toc:" >> "$REPORT_FILE"
echo ":toc-title:" >> "$REPORT_FILE"
echo "" >> "$REPORT_FILE"

# GitLab users and roles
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

# 1. Generate user_list.txt
> "$USER_LIST_FILE"
for USERNAME in "${!MEMBERS[@]}"; do
  echo "$USERNAME" >> "$USER_LIST_FILE"
done

# 2. Generate individual reports
for USERNAME in "${!MEMBERS[@]}"; do
  IFS='|' read -r FULL_NAME ROLE <<< "${MEMBERS[$USERNAME]}"
  DISPLAY_NAME="$FULL_NAME ($ROLE)"
  echo "Generating report for $DISPLAY_NAME ..."

  uv run gitlab-extractor.py timelogs \
    --group "$GROUP" \
    --username "$USERNAME" \
    --start-date "$START_DATE" \
    --end-date "$END_DATE" \
    --group-by summary \
    --access-token "$GITLAB_EXTRACTOR_TOKEN" \
    > temp_output.adoc

  if grep -q "Erfasster Zeitaufwand" temp_output.adoc; then
    echo -e "== $DISPLAY_NAME\n" >> "$REPORT_FILE"
    cat temp_output.adoc >> "$REPORT_FILE"
    echo "" >> "$REPORT_FILE"
  else
    echo "No data found for $DISPLAY_NAME or request failed."
  fi
done

rm -f temp_output.adoc

# 3. Generate Overview.csv for diagram
echo "Generating overview for diagram..."
uv run gitlab-extractor.py \
  --overview \
  --group "$GROUP" \
  --user-list "$USER_LIST_FILE" \
  --group-by summary \
  --access-token "$GITLAB_EXTRACTOR_TOKEN"

# 4. Create diagram
echo "Generating diagram..."
python diagram.py

# 5. Embed diagram in report
echo "" >> "$REPORT_FILE"
echo "== Zeitaufwand im Vergleich" >> "$REPORT_FILE"
echo "" >> "$REPORT_FILE"
echo "image::Projektabrechnung/Zeitaufwand.png[width=800,align=center]" >> "$REPORT_FILE"

echo "Sprintbericht geschrieben: $REPORT_FILE"
echo "Diagramm gespeichert als: Zeitaufwand.png"
