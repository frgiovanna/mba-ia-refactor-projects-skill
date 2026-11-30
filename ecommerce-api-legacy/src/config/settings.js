module.exports = Object.freeze({
  port: Number.parseInt(process.env.PORT || '3000', 10),
  adminToken: process.env.ADMIN_API_TOKEN,
});
