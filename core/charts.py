def prepare_dashboard_analytics(roster_data):
    """
    Parses the student roster to compute clean analytics metrics 
    for the frontend Chart.js components.
    """
    default_payload = {
        'scatter_data': [], 
        'status_counts': {'on_track': 0, 'needs_attention': 0, 'critical': 0}, 
        'assessment_averages': {'quiz': 0, 'midterm': 0, 'final': 0}
    }
    
    if not roster_data:
        return default_payload

    # Filter out students with unpopulated data
    plottable = [
        row for row in roster_data
        if row.get('attendance') is not None and row.get('final') is not None
    ]

    if not plottable:
        return default_payload

    scatter_data = []
    status_counts = {'on_track': 0, 'needs_attention': 0, 'critical': 0}
    quiz_total = midterm_total = final_total = 0
    count = len(plottable)

    for row in plottable:
        # Scatter data point
        scatter_data.append({
            'x': row['attendance'],
            'y': row['final'],
            'label': row['username'],
            'status': row['risk_status']
        })

        # Count status distribution
        status = row.get('risk_status')
        if status == 'On Track':
            status_counts['on_track'] += 1
        elif status == 'Needs Attention':
            status_counts['needs_attention'] += 1
        elif status == 'Critical':
            status_counts['critical'] += 1

        # Sum for averages
        quiz_total += row.get('quiz_score', 0)
        midterm_total += row.get('midterm', 0)
        final_total += row.get('final', 0)

    # Compute averages
    assessment_averages = {
        'quiz': round(quiz_total / count, 1) if count > 0 else 0,
        'midterm': round(midterm_total / count, 1) if count > 0 else 0,
        'final': round(final_total / count, 1) if count > 0 else 0
    }

    return {
        'scatter_data': scatter_data,
        'status_counts': status_counts,
        'assessment_averages': assessment_averages
    }
