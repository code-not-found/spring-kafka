package com.codenotfound.kafka.integration.channel;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.integration.dsl.IntegrationFlow;
import org.springframework.integration.kafka.dsl.Kafka;
import org.springframework.kafka.core.ConsumerFactory;

@Configuration
public class ConsumingChannelConfig {

  @Bean
  public IntegrationFlow consumingFlow(ConsumerFactory<String, String> consumerFactory,
      @Value("${app.topic.spring-integration}") String topic,
      CountDownLatchHandler countDownLatchHandler) {
    return IntegrationFlow.from(Kafka.messageDrivenChannelAdapter(consumerFactory, topic))
        .channel("consumingChannel")
        .handle(countDownLatchHandler)
        .get();
  }
}
