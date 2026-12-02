import { MetricData } from "../types";
function Metric(
  {
    label,
    value,
    detail,
    positive=false
  }:MetricData
){
  return (
    <div className="metric">
      <p className="eyebrow">
        {label}
      </p>
      <strong>
        {value}
      </strong>
      <span className={positive?"positive":""}>
        {detail}
      </span>
    </div>
  );
}
export default Metric;