const { NodeTracerProvider } = require('@opentelemetry/sdk-node');
const { JaegerExporter } = require('@opentelemetry/exporter-jaeger');
const { Resource } = require('@opentelemetry/resources');
const { SemanticResourceAttributes } = require('@opentelemetry/semantic-conventions');
const { BatchSpanProcessor } = require('@opentelemetry/sdk-trace-base');
const { registerInstrumentations } = require('@opentelemetry/instrumentation');
const { ExpressInstrumentation } = require('@opentelemetry/instrumentation-express');
const { HttpInstrumentation } = require('@opentelemetry/instrumentation-http');
const { RedisInstrumentation } = require('@opentelemetry/instrumentation-redis-4');

const isEnabled = process.env.OTEL_ENABLED === 'true';

let tracerProvider;

function initTracing(serviceName = 'crystalcastle-api') {
  if (!isEnabled) {
    console.log('🔍 Tracing disabled (OTEL_ENABLED not true)');
    return null;
  }

  const jaegerExporter = new JaegerExporter({
    endpoint: process.env.JAEGER_ENDPOINT || 'http://jaeger:14268/api/traces',
  });

  tracerProvider = new NodeTracerProvider({
    resource: new Resource({
      [SemanticResourceAttributes.SERVICE_NAME]: serviceName,
      [SemanticResourceAttributes.SERVICE_VERSION]: process.env.npm_package_version || '1.0.0',
      environment: process.env.NODE_ENV || 'development',
    }),
  });

  tracerProvider.addSpanProcessor(new BatchSpanProcessor(jaegerExporter));
  tracerProvider.register();

  registerInstrumentations({
    instrumentations: [
      new HttpInstrumentation({
        ignoreIncomingPaths: ['/health', '/metrics'],
      }),
      new ExpressInstrumentation(),
      new RedisInstrumentation(),
    ],
  });

  console.log(`🔍 Tracing initialized for: ${serviceName}`);
  return tracerProvider;
}

function getTracer(name = 'crystalcastle-api') {
  const { trace } = require('@opentelemetry/api');
  return trace.getTracer(name);
}

function shutdownTracing() {
  if (tracerProvider) {
    return tracerProvider.shutdown();
  }
  return Promise.resolve();
}

module.exports = { initTracing, getTracer, shutdownTracing };