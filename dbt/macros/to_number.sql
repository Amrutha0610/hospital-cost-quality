{# Turn text into a number. "N/A", "Too Few to Report" and similar become null, never zero. #}
{% macro to_number(column) %}
    case
        when replace(trim({{ column }}), ',', '') ~ '^-?[0-9]*[.]?[0-9]+$'
        then replace(trim({{ column }}), ',', '')::numeric
    end
{% endmacro %}
