//---------------------------------------------------------------------
// inv.inv Metric Panel
//---------------------------------------------------------------------
// Copyright (C) 2007-2023 The NOC Project
// See LICENSE for details
//---------------------------------------------------------------------
console.debug("Defining NOC.inv.inv.plugins.metric.MetricPanel");

Ext.define("NOC.inv.inv.plugins.metric.MetricPanel", {
  extend: "Ext.panel.Panel",
  requires: [
    "NOC.inv.inv.plugins.metric.MetricModel",
  ],
  title: t("header-metric"),
  closable: false,
  itemId: "metricPanel",
  border: false,
  initComponent: function(){
    var me = this;
    me.groupingFeature = Ext.create("Ext.grid.feature.Grouping", {
      startCollapsed: false,
    });
    // Metric Store
    me.store = Ext.create("Ext.data.Store", {
      model: "NOC.inv.inv.plugins.metric.MetricModel",
      groupField: "component",
    });
    Ext.apply(me, {
      tbar: [
        "->",
        {
          text: t("help-refresh"),
          scope: me,
          handler: me.refreshMetric,
        },
        {
          enableToggle: true,
          itemId: "rangesBtn",
          text: t("header-ranges") + ": " + t("btn-relative"),
          handler: me.rangeStyleToggle,
        },
        {
          text: t("btn-collapse-all"),
          handler: me.collapseAll,
        },
        {
          text: t("btn-expand-all"),
          handler: me.expandAll,
        },
      ],
      items: [
        {
          xtype: "grid",
          border: false,
          autoScroll: true,
          stateful: true,
          stateId: "inv.inv-metric-grid",
          bufferedRenderer: false,
          store: me.store,
          columns: [
            {
              text: t("app-title-metrictype"),
              dataIndex: "name",
            },
            {
              text: t("header-value"),
              dataIndex: "value",
              renderer: this.valueRenderer,
              editor: {
                xtype: "textfield",
              },
            },
            {
              text: t("btn-units"),
              dataIndex: "units__label",
            },
            {
              text: t("app-title-alarm"),
              dataIndex: "oper_state__label",
            },
            {
              xtype: "widgetcolumn",
              width: 100,
              widget: {
                xtype: "button",
                text: t("header-graph"),
                handler: function(){
                  // var record = btn.getWidgetRecord();
                  // var dataIndex = btn.getWidgetColumn().dataIndex;
                  // var value = record.get(dataIndex);
                  window.open("http://127.0.0.1", "_blank");
                },
              },
            },
          ],
          features: [me.groupingFeature],
          viewConfig: {
            enableTextSelection: true,
          },
        },
      ],
    });
    me.callParent();
  },
  preview: function(data, objectId){
    var me = this;
    me.currentId = objectId;
    me.store.loadData(data);
  },
  refreshMetric: function(){
    var me = this;

    NOC.api.requestLegacy({
      url: "/inv/inv/" + me.currentId + "/plugin/metric/",
      method: "GET",
      scope: me,
      success: function(response){
        var data = Ext.decode(response.responseText);
        me.preview(data, me.currentId);
      },
      failure: function(){
        NOC.error(t("msg-failed-to-get-data-for-plugin") + " metric");
      },
    });
  },
  rangeStyleToggle: function(btn){
    if(btn.pressed){
      btn.setText(t("header-ranges") + ": " + t("msg-absolute"));
    } else{
      btn.setText(t("header-ranges") + ": " + t("btn-relative"));
    }
    this.up("[itemId=metricPanel]").down("[xtype=grid]").getView().refresh();
  },
  collapseAll: function(){
    this.up("[itemId=metricPanel]").groupingFeature.collapseAll();
  },
  expandAll: function(){
    this.up("[itemId=metricPanel]").groupingFeature.expandAll();
  },
  valueRenderer: function(value, metaData, record){
    var val, result = "",
      rangeStyle = this.up().down("[itemId=rangesBtn]").pressed,
      percent = (Math.abs(record.get("max_value")) + Math.abs(record.get("min_value"))) / 100;
    if(Ext.isEmpty(record.get("min_value")) || Ext.isEmpty(record.get("max_value"))){
      return value
    }
    if(Ext.isEmpty(record.get("ranges"))){
      return value
    }

    val = rangeStyle ? (value - record.get("min_value")) / percent : record.get("relative_position");
    result += "<div data-value='" + value + "' class='noc-metric-value' style='left:" + val + "%'></div>";
    result += "<div class='noc-metric-container'>";
    result += "<div class='noc-metric-range noc-metric-green-range'></div>";
    Ext.each(record.get("ranges"), function(range){
      var start = rangeStyle ? ((range.left - record.get("min_value")) / percent) : range.relative_position.left,
        end = rangeStyle ? ((range.right - record.get("min_value")) / percent) : range.relative_position.right;
      result += "<div class='noc-metric-range' style='left: " + start + "%; width: " + (end - start) + "%; background: " + range.color + ";'></div>";
    });
    result += "</div>";
    return result;
  },
});
