import QtQuick
import Quickshell.Io
import qs.Commons
import qs.Commons as Commons
import qs.Ui

BarWidget {
  id: root
  moduleName: "zaneramseygp.health"
  implicitWidth: button.implicitWidth
  implicitHeight: button.implicitHeight
  property bool popupOpen: false
  property bool failed: false
  property var readings: ({})
  property var samples: []
  readonly property bool low: readings.free != null && readings.free < 10
  function close() { popupOpen = false }
  function refresh() { if (!probe.running) probe.running = true }
  onPopupOpenChanged: if (popupOpen) refresh()

  Translations { id: strings; directory: Qt.resolvedUrl("i18n") }
  Timer { running: root.popupOpen; interval: 10000; repeat: true; onTriggered: root.refresh() }
  Process {
    id: probe
    command: ["/usr/bin/python3", decodeURIComponent(Qt.resolvedUrl("sample.py").toString().replace(/^file:\/\//, ""))]
    stdout: StdioCollector {
      onStreamFinished: {
        try {
          root.readings = JSON.parse(text)
          if (root.readings.memory != null)
            root.samples = root.samples.concat([root.readings.memory]).slice(-24)
          root.failed = false
        } catch (e) { root.failed = true }
      }
    }
    onExited: function(code) { if (code !== 0) root.failed = true }
  }
  WidgetButton {
    id: button
    anchors.fill: parent
    bar: root.bar
    text: ""
    active: root.low || root.failed || root.readings.system > 0 || root.readings.user > 0
    tooltipText: strings.t("title")
    onPressed: root.popupOpen = !root.popupOpen
  }
  PopupCard {
    id: popup
    anchorItem: root
    bar: root.bar
    owner: root
    open: root.popupOpen
    contentWidth: popup.fittedContentWidth(Style.space(336))
    contentHeight: popup.fittedContentHeight(column.implicitHeight)
    Column {
      id: column
      width: parent.width
      spacing: Style.space(8)
      component LabelText: Text {
        textFormat: Text.PlainText
        color: Commons.Color.popups.text
        font.family: Style.font.family
        font.pixelSize: Style.font.body
        elide: Text.ElideRight
      }
      LabelText {
        width: parent.width
        font.bold: true
        text: strings.t(root.failed ? "error" : root.low ? "low" : "title")
        color: root.low || root.failed ? Commons.Color.urgent : Commons.Color.popups.text
      }
      Repeater {
        model: ["free", "memory", "pressure", "temp", "throttle", "battery", "system", "user"]
        delegate: Row {
          required property string modelData
          property var reading: root.readings[modelData]
          property string unit: ({free:" GiB", memory:"%", pressure:"%", temp:" °C", battery:"%"})[modelData] || ""
          width: column.width
          LabelText { width: parent.width - result.width - Style.space(6); text: strings.t(parent.modelData) }
          LabelText {
            id: result
            text: parent.reading == null ? "—" : Commons.I18n.formatNumber(parent.reading) + parent.unit
          }
        }
      }
      LabelText { width: parent.width; text: strings.t("history") }
      Row {
        width: parent.width
        height: Style.space(30)
        spacing: 2
        Repeater {
          model: root.samples
          Rectangle {
            required property int modelData
            width: (column.width - 46) / 24
            height: Math.max(1, parent.height * modelData / 100)
            anchors.bottom: parent.bottom
            color: Commons.Color.popups.text
          }
        }
      }
    }
  }
}
