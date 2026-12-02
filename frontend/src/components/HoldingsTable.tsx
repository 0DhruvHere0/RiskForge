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