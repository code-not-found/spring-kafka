package com.codenotfound.kafka.consumer;

import java.util.concurrent.CountDownLatch;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

import com.codenotfound.model.Bar;
import com.codenotfound.model.Foo;

@Component
public class Receiver {

  private static final Logger LOGGER = LoggerFactory.getLogger(Receiver.class);

  private final CountDownLatch latch = new CountDownLatch(2);

  private volatile Bar receivedBar;

  private volatile Foo receivedFoo;

  public CountDownLatch getLatch() {
    return latch;
  }

  public Bar getReceivedBar() {
    return receivedBar;
  }

  public Foo getReceivedFoo() {
    return receivedFoo;
  }

  @KafkaListener(topics = "${app.topic.bar}")
  public void receiveBar(Bar bar) {
    LOGGER.info("received {}", bar);
    receivedBar = bar;
    latch.countDown();
  }

  @KafkaListener(topics = "${app.topic.foo}")
  public void receiveFoo(Foo foo) {
    LOGGER.info("received {}", foo);
    receivedFoo = foo;
    latch.countDown();
  }
}
