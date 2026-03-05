from PyQt5.QtCore import QPropertyAnimation, QRect, QEasingCurve, QTimer
from PyQt5.QtGui import QColor

def flash_row(table, row, duration=800):
    """
    Briefly change the background color of a row to yellow and fade back.
    """
    from PyQt5.QtGui import QBrush, QColor
    
    original_colors = []
    
    # Store original colors and set yellow background
    for col in range(table.columnCount()):
        item = table.item(row, col)
        if item is None:
            continue
        original = item.background()
        original_colors.append((col, original))
        yellow_brush = QBrush(QColor(255, 255, 0, 100))  # Yellow with transparency
        item.setBackground(yellow_brush)
    
    # Revert after duration
    def _restore():
        for col, original in original_colors:
            item = table.item(row, col)
            if item:
                item.setBackground(original)
    
    QTimer.singleShot(duration, _restore)


def slide_widget(widget, start_rect, end_rect, duration=300):
    """
    Slide a widget from start_rect to end_rect using animation.
    """
    anim = QPropertyAnimation(widget, b'geometry')
    anim.setDuration(duration)
    anim.setStartValue(start_rect)
    anim.setEndValue(end_rect)
    anim.setEasingCurve(QEasingCurve.OutCubic)
    anim.start()
    return anim


def pulse_widget(widget, duration=500):
    """
    Pulse the opacity of a widget to draw attention.
    """
    anim = QPropertyAnimation(widget, b'windowOpacity')
    anim.setDuration(duration)
    anim.setStartValue(1.0)
    anim.setKeyValueAt(0.5, 0.3)
    anim.setEndValue(1.0)
    anim.setEasingCurve(QEasingCurve.InOutQuad)
    anim.start()
    return anim