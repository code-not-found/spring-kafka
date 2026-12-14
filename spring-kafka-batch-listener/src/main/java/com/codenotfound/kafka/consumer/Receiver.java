package com.codenotfound.kafka.consumer;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.CountDownLatch;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.kafka.support.KafkaHeaders;
import org.springframework.messaging.handler.annotation.Header;
import org.springframework.stereotype.Component;

@Component
public class Receiver {

  private static final Logger LOGGER = LoggerFactory.getLogger(Receiver.class);

  public static final int COUNT = 20;

  private final CountDownLatch latch = new CountDownLatch(COUNT);

  private final List<Integer> batchSizes = new CopyOnWriteArrayList<>();

  public CountDownLatch getLatch() {
    return latch;
  }

  public List<Integer> getBatchSizes() {
    return batchSizes;
  }

  @KafkaListener(id = "batch-listener", topics = "${app.topic.batch}")
  public void receive(List<String> data,
      @Header(KafkaHeaders.RECEIVED_PARTITION) List<Integer> partitions,
      @Header(KafkaHeaders.OFFSET) List<Long> offsets) {

    LOGGER.info("start of batch receive of {} messages", data.size());
    batchSizes.add(data.size());
    for (int i = 0; i < data.size(); i++) {
      LOGGER.info("received message='{}' with partition-offset='{}'",
          data.get(i), partitions.get(i) + "-" + offsets.get(i));
      // handle message
      latch.countDown();
    }
    LOGGER.info("end of batch receive");
  }
}
