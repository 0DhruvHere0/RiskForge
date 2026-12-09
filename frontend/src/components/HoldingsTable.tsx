import { Holding } from "../types";
function HoldingsTable({
  holdings
}:{
  holdings:Holding[];
}){
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>
              Asset
            </th>
            <th>
              Type
            </th>
            <th>
              Quantity
            </th>
            <th>
              Current value
            </th>
            <th>
              Return
            </th>
            <th>
              Regime
            </th>
          </tr>
        </thead>
        <tbody>
          {holdings.length===0&&(
            <tr>
              <td colSpan={6}>
                <span className="muted">
                  No holdings yet. Add your first investment to begin tracking your portfolio.
                </span>
              </td>
            </tr>
          )}
          {holdings.map((holding)=>(
            <tr key={holding.symbol}>
              <td>
                <strong>
                  {holding.symbol}
                </strong>
                <small>
                  {holding.name}
                </small>
              </td>
              <td>
                {holding.type}
              </td>
              <td>
                {holding.quantity}
              </td>
              <td>
                {holding.value}
              </td>
              <td className="positive">
                {holding.returnValue}
              </td>
              <td>
                <span className="status normal">
                  {holding.regime}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
export default HoldingsTable;
