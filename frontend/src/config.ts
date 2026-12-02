const gatewayUrl=import.meta.env.VITE_RISKFORGE_GATEWAY_URL||"http://127.0.0.1:9000";
const apiKey=import.meta.env.VITE_RISKFORGE_API_KEY||"";
export const frontendConfig={
  gatewayUrl:gatewayUrl.replace(/\/$/,""),
  apiKey
};