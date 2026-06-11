# Enforce headless (non-interactive) backend BEFORE importing pyplot.
# This prevents the Flask server thread from trying to open a display window.
import matplotlib
matplotlib.use('Agg')

import io
import base64
import matplotlib.pyplot as plt
import seaborn as sns


# ---------------------------------------------------------------------------
# Generate a scatter / regression chart: Attendance (%) vs Final Score
# ---------------------------------------------------------------------------
def generate_attendance_vs_grades_chart(roster_data):
    """
    Build an in-memory PNG chart from the faculty student roster and return
    it as a Base64-encoded string ready for embedding in an <img> tag.

    Args:
        roster_data (list[dict]): Output of get_faculty_student_roster().
                                  Each dict has keys: attendance, final, etc.

    Returns:
        str: Base64 PNG string, or "" if there is no plottable data.
    """
    # Filter to only students who have both an attendance and final score
    plottable = [
        s for s in roster_data
        if s.get('attendance') is not None and s.get('final') is not None
    ]

    # Fallback: nothing to plot yet — let the template hide the image block
    if not plottable:
        return ""

    try:
        # Extract raw value lists
        attendance_values = [s['attendance'] for s in plottable]
        final_scores      = [s['final']      for s in plottable]

        # Initialise the figure with our UI's dark colour scheme
        fig, ax = plt.subplots(figsize=(6, 4))
        fig.patch.set_facecolor('#1a1d24')   # outer background
        ax.set_facecolor('#121418')           # plot area background

        # Draw a regression scatter plot using seaborn
        sns.regplot(
            x=attendance_values,
            y=final_scores,
            ax=ax,
            color='#2563eb',                 # blue scatter points + line
            scatter_kws={'alpha': 0.75, 's': 50},
            line_kws={'linewidth': 1.5}
        )

        # Axis labels and title — light text to match the dark UI
        ax.set_xlabel('Attendance (%)', color='#f3f4f6', fontsize=11)
        ax.set_ylabel('Final Examination Score', color='#f3f4f6', fontsize=11)
        ax.set_title('Attendance vs Final Score', color='#f3f4f6', fontsize=13, pad=12)

        # Tick colours
        ax.tick_params(colors='#9ca3af')

        # Subtle grid lines
        ax.grid(True, color='#242831', linewidth=0.6, linestyle='--')

        # Keep the plot box spines consistent with the dark theme
        for spine in ax.spines.values():
            spine.set_edgecolor('#242831')

        # Save the figure into a memory buffer — no disk writes
        buf = io.BytesIO()
        plt.savefig(
            buf,
            format='png',
            bbox_inches='tight',
            facecolor=fig.get_facecolor(),
            edgecolor='none'
        )
        buf.seek(0)

        # Encode raw bytes as a Base64 text string for the <img> src attribute
        string_data = base64.b64encode(buf.getvalue()).decode('utf-8')

        # Always close the figure to free Matplotlib's internal memory
        plt.close(fig)

        return string_data

    except Exception as e:
        print(f"[CHARTS] Chart generation failed: {e}")
        plt.close('all')   # clean up any partially-built figures
        return ""
