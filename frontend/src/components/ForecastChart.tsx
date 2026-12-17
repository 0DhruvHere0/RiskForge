interface ForecastChartProps {
  median?:number;
  lower?:number;
  upper?:number;
  paths?:number[][];
  historicalValues?:number[];
  currency?:string;
}
function moneyLabel(value:number,currency:string){
  const prefix=currency==="INR"?"₹":`${currency} `;
  if(value<1000){
    return `${prefix}${Math.round(value)}`;
  }
  if(value>=100000){
    return currency==="INR"
      ?`₹${(value/100000).toFixed(1)}L`
      :`${currency} ${(value/1000000).toFixed(1)}M`;
  }
  return `${prefix}${Math.round(value/1000)}K`;
}
function ForecastChart({
  median,
  lower,
  upper,
  paths=[],
  historicalValues=[],
  currency="INR"
}:ForecastChartProps){
  const hasPaths=paths.length>0;
  const visiblePaths=paths.slice(0,48);
  const historical=historicalValues.filter(
    (value)=>Number.isFinite(value)
  );
  const allValues=[...historical,...visiblePaths.flat()];
  const minimum=allValues.length>0
    ?Math.min(...allValues)
    :lower||110000;
  const maximum=allValues.length>0
    ?Math.max(...allValues)
    :upper||250000;
  const startValue=historical.length>0
    ?historical[historical.length-1]
    :hasPaths
      ?visiblePaths[0][0]
    :(lower||110000);
  const chartMinimum=Math.min(minimum,startValue);
  const chartMaximum=Math.max(maximum,startValue);
  const range=Math.max(chartMaximum-chartMinimum,1);
  const useLogScale=chartMinimum>0&&chartMaximum/chartMinimum>4;
  const scaleMinimum=useLogScale?Math.log(chartMinimum):chartMinimum;
  const scaleMaximum=useLogScale?Math.log(chartMaximum):chartMaximum;
  const scaleRange=Math.max(scaleMaximum-scaleMinimum,1);
  const y=(value:number)=>{
    const scaled=useLogScale?Math.log(Math.max(value,1)):value;
    return 230-((scaled-scaleMinimum)/scaleRange)*190;
  };
  const middleValue=useLogScale
    ?Math.sqrt(chartMinimum*chartMaximum)
    :(chartMaximum+chartMinimum)/2;
  const pathData=(path:number[])=>path.map((value,index)=>{
    const x=400+(370*index/Math.max(path.length-1,1));
    return `${index===0?"M":"L"}${x.toFixed(1)} ${y(value).toFixed(1)}`;
  }).join(" ");
  const historicalDataPath=historical.length>0
    ?historical.map((value,index)=>{
      const x=40+(360*index/Math.max(historical.length-1,1));
      return `${index===0?"M":"L"}${x.toFixed(1)} ${y(value).toFixed(1)}`;
    }).join(" ")
    :`M40 218 L400 ${y(startValue).toFixed(1)}`;
  return (
    <div className="forecast-chart">
      <div className="chart-axis">
        <span>
          {moneyLabel(chartMaximum,currency)}
        </span>
        <span>
          {moneyLabel(middleValue,currency)}
        </span>
        <span>
          {moneyLabel(chartMinimum,currency)}
        </span>
      </div>
      <svg
        viewBox="0 0 800 260"
        role="img"
        aria-label={hasPaths?`${visiblePaths.length} displayed portfolio simulation paths`:"Portfolio forecast chart"}
      >
        <path
          className="grid-line"
          d="M40 40H770M40 110H770M40 180H770M40 230H770"
        />
        <path
          className="historical-line"
          d={historicalDataPath}
        />
        {visiblePaths.map((path,index)=>(
          <path
            className="simulation-path"
            d={pathData(path)}
            key={`simulation-${index}`}
          />
        ))}
        {!hasPaths&&(
          <>
            <path
              className="forecast-band"
              d="M400 178 C520 150 640 75 770 35 L770 180 C640 190 520 200 400 178Z"
            />
            <path
              className="forecast-line"
              d="M400 178 C520 164 640 120 770 92"
            />
          </>
        )}
        <line
          className="today-line"
          x1="400"
          y1="20"
          x2="400"
          y2="235"
        />
      </svg>
      <div className="chart-labels">
        <span>
          Historical
        </span>
        <span>
          Today
        </span>
        <span>
          +5Y
        </span>
        <span>
          +10Y
        </span>
      </div>
    </div>
  );
}
export default ForecastChart;
