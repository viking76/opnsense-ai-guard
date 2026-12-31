<div class="content-box">
    {{ partial("layout_partials/base_form",['fields':generalForm,'id':'frm_general_settings'])}}
    <div class="col-md-12">
        <hr />
        <button class="btn btn-primary" id="saveAct" type="button"><b>{{ lang._('Save') }}</b></button>
    </div>

    <h3>{{ lang._('Anomalies') }}</h3>
    <div id="anomalies"></div>
    <h3>{{ lang._('Incidents') }}</h3>
    <div id="incidents"></div>

    <h3>{{ lang._('Validate') }}</h3>
    <input id="entity_id" type="text" placeholder="ANOM-... or INC-..." />
    <select id="action">
        <option value="confirm">Confirm</option>
        <option value="dismiss">Dismiss</option>
    </select>
    <button class="btn btn-primary" id="validateAct" type="button">{{ lang._('Validate') }}</button>
</div>

<script>
    $(function() {
        var data_get_map = {'frm_general_settings':"/api/ai_guard/general/get"};
        mapDataToFormUI(data_get_map).done(function(data){
            formatTokenizersUI();
            $('.selectpicker').selectpicker('refresh');
        });

        $("#saveAct").click(function(){
            saveFormToEndpoint(url="/api/ai_guard/general/set", formid='frm_general_settings');
        });

        function render(id, rows) {
            var list = $('<ul>');
            rows.forEach(function(row){
                $('<li>').text(row.title || row.explanation || row.id).appendTo(list);
            });
            $('#' + id).empty().append(list);
        }

        function load() {
            $.getJSON('/api/ai_guard/analysis/anomalies', function(rows){
                render('anomalies', rows);
            });
            $.getJSON('/api/ai_guard/analysis/incidents', function(rows){
                render('incidents', rows);
            });
        }

        $("#validateAct").click(function(){
            $.post('/api/ai_guard/analysis/validate', {
                entity_type: 'anomaly',
                entity_id: $('#entity_id').val(),
                action: $('#action').val(),
                decided_by: 'admin',
                comment: ''
            }).done(load);
        });

        load();
    });
</script>
